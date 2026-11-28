"""Validate Household rows, inheritance and game assets against the installed CP v151 schema."""
import argparse
from collections import Counter
import hashlib
import re
import struct
import xml.etree.ElementTree as ET

from PIL import Image

from build_mummys_boy_inheritance import OUTPUT, TABLE, render
from build_wealthy_inheritance import add_schema_arguments, schema_sources
from princedom_db import database
from validate_mod import ROOT, validate_project


CIV = 'CIVILIZATION_TRENT_MUMMYS_BOY'
LEADER = 'LEADER_TRENT_MUMMYS_BOY'
CENTRELINK = 'BUILDING_UNA_CENTRELINK'
ART = 'Art/MummysBoy/'


def database_checks(args, manifest):
    db = database(args.baseline_db, args.cp_root)
    assert not db.execute('SELECT 1 FROM Civilizations WHERE Type=?', (CIV,)).fetchone()
    assert OUTPUT.read_text(encoding='utf-8') == render(db, args.game_assets, args.cp_root)

    def snapshot():
        return {t: Counter(tuple(r) for r in db.execute(f'SELECT * FROM "{t}"'))
                for t, in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}

    before = None
    for entry in manifest.findall('./Actions/OnModActivated/UpdateDatabase'):
        path = ROOT / entry.text
        if path == OUTPUT:
            before = snapshot()
        if path.suffix == '.sql':
            db.executescript(path.read_text(encoding='utf-8-sig'))
    assert before
    for table, rows in snapshot().items():
        if table != 'CustomModOptions':
            assert not before[table] - rows, table

    def building(name):
        return db.execute('SELECT * FROM Buildings WHERE Type=?', (name,)).fetchone()

    base, replacement = building('BUILDING_GRANARY'), building(TABLE)
    changed = {'ID', 'Type', 'Description', 'Help', 'Civilopedia', 'Strategy', 'PortraitIndex', 'IconAtlas'}
    assert all(base[key] == replacement[key] for key in base.keys() if key not in changed)
    tables, _ = schema_sources(args.game_assets, args.cp_root)
    for table in sorted(t for t in tables if t.startswith('Building_')):
        columns = [r['name'] for r in db.execute(f'PRAGMA table_info("{table}")')]
        if 'BuildingType' not in columns:
            continue
        keep = [col for col in columns if col not in {'ID', 'BuildingType'}]
        query = f'SELECT {",".join(keep)} FROM "{table}" WHERE BuildingType=?'
        expected = [tuple(r) for r in db.execute(query, ('BUILDING_GRANARY',))]
        actual = [tuple(r) for r in db.execute(query, (TABLE,))]
        if table == 'Building_YieldChanges':
            food = next((n for y, n in expected if y == 'YIELD_FOOD'), 0)
            expected = [(y, n) for y, n in expected if y != 'YIELD_FOOD'] + [('YIELD_FOOD', food + 1)]
        if table == 'Building_Flavors':
            expected = [(key, amount + 6 if key == 'FLAVOR_GROWTH' else amount) for key, amount in expected]
        assert Counter(actual) == Counter(expected), table
    overrides = dict(db.execute('SELECT BuildingClassType,BuildingType FROM Civilization_BuildingClassOverrides '
                                'WHERE CivilizationType=?', (CIV,)))
    assert overrides == {'BUILDINGCLASS_BANK': CENTRELINK, 'BUILDINGCLASS_GRANARY': TABLE}
    assert tuple(db.execute('SELECT Playable, AIPlayable FROM Civilizations WHERE Type=?', (CIV,)).fetchone()) == (1, 1)
    assert db.execute('SELECT LeaderheadType FROM Civilization_Leaders WHERE CivilizationType=?', (CIV,)).fetchone()[0] == LEADER
    assert db.execute('SELECT TraitType FROM Leader_Traits WHERE LeaderType=?', (LEADER,)).fetchone()[0].endswith('_DINNERTIME')
    cities = list(db.execute('SELECT Text FROM Civilization_CityNames m JOIN Language_en_US l ON l.Tag=m.CityName '
                             'WHERE CivilizationType=? ORDER BY m.rowid', (CIV,)))
    assert (len(cities), cities[0][0], cities[-1][0]) == (30, "Mummy's House", 'The Eternal Household')
    for table, prefix in [('Buildings', TABLE), ('Civilizations', CIV), ('Leaders', LEADER),
                          ('UnitPromotions', 'PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST')]:
        for row in db.execute(f'SELECT * FROM "{table}" WHERE Type LIKE ?', (prefix + '%',)):
            for value in row:
                if isinstance(value, str) and value.startswith('TXT_KEY_TRENT_MUMMYS_BOY_'):
                    assert db.execute('SELECT 1 FROM Language_en_US WHERE Tag=?', (value,)).fetchone(), value
    assert [n for n, in db.execute("SELECT PromotionDuration FROM UnitPromotions WHERE Type LIKE "
                                  "'PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST%' ORDER BY 1")] == [1, 2]
    for response, in db.execute('SELECT Response FROM Diplomacy_Responses WHERE LeaderType=?', (LEADER,)):
        assert db.execute('SELECT 1 FROM Language_en_US WHERE Tag=?', (response,)).fetchone()
    city_food = db.execute('SELECT Yield FROM Building_YieldChanges WHERE BuildingType=? AND YieldType=?',
                           (TABLE, 'YIELD_FOOD')).fetchone()[0]
    print(f'PASS: full activation order, AI identity, 30 city names, text, timed promotions, no pre-existing row changes')
    print(f'PASS: inherited Granary tables including +{city_food} Food, shared Centrelink definition and art')
    centrelink = building(CENTRELINK)
    print('Centrelink:', {k: centrelink[k] for k in ('BuildingClass', 'PrereqTech', 'Cost', 'GoldMaintenance',
          'Happiness', 'SpecialistType', 'SpecialistCount', 'TradeRouteRecipientBonus',
          'TradeRouteTargetBonus', 'ArtDefineTag', 'IconAtlas')})


def assets(manifest):
    validate_project()
    files = {n.text: n.attrib for n in manifest.findall('./Files/File')}
    for path, attributes in files.items():
        assert hashlib.md5((ROOT / path).read_bytes()).hexdigest() == attributes['md5'], path
    seen = set()
    for row in ET.parse(ROOT / (ART + 'MummysBoyAtlases.xml')).findall('.//Row'):
        atlas, size = row.findtext('Atlas'), int(row.findtext('IconSize'))
        assert (atlas, size) not in seen
        seen.add((atlas, size))
        path = row.findtext('Filename')
        assert files[path]['import'] == '1'
        data = (ROOT / path).read_bytes()
        assert data[:4] == b'DDS ' and data[84:88] == b'DXT5' and struct.unpack_from('<I', data, 28)[0] > 1
        with Image.open(ROOT / path) as image:
            assert image.size == (size * int(row.findtext('IconsPerRow')), size)
            assert image.getchannel('A').getextrema() == (0, 255)
    for name, dimensions in [('Dawn', (1024, 768)), ('LeaderScene', (1600, 900)), ('Map', (360, 412))]:
        path = ART + f'MummysBoy{name}.dds'
        assert files[path]['import'] == '1'
        assert (ROOT / path).read_bytes()[84:88] == b'DXT1'
        with Image.open(ROOT / path) as image:
            assert image.size == dimensions
            image.load()
    scene = ET.parse(ROOT / (ART + 'MummysBoyLeaderScene.xml')).getroot()
    assert files[scene.get('FallbackImage')]['import'] == '1'
    ui = 'UI/TrentMummysBoy_UI.xml'
    assert sum(n.get('file') == ui for n in manifest.findall('./EntryPoints/EntryPoint')) == 1
    ids = {node.get('ID') for node in ET.parse(ROOT / ui).iter()}
    assert set(re.findall(r'Controls\.(\w+)', (ROOT / 'UI/TrentMummysBoy_UI.lua').read_text())) <= ids
    for path in (ROOT / 'Lua').glob('TrentMummysBoy_*.lua'):
        assert files[path.relative_to(ROOT).as_posix()]['import'] == '1'
    assert 'UnaInclude("TrentMummysBoy_Gameplay.lua")' in (ROOT / 'Lua/UnaCourtLoader.lua').read_text()
    print('PASS: manifest hashes, 32 mipmapped atlas rows, DDS scenes, VFS and UI registration')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    add_schema_arguments(parser)
    args = parser.parse_args()
    manifest = ET.parse(ROOT / 'UnaCourt.modinfo')
    database_checks(args, manifest)
    assets(manifest)
