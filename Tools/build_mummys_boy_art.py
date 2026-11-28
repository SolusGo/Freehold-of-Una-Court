"""Convert the commissioned Household source images to Civ V DDS assets."""
from PIL import Image, ImageOps

from build_princedom_art import dds
from build_ultimate_art import build_leader_icon
from validate_mod import ROOT


SOURCE = ROOT / 'Art/Source/MummysBoy'
OUT = ROOT / 'Art/MummysBoy'
PREFIX = 'TRENT_MUMMYS_BOY_'


def load(name):
    with Image.open(SOURCE / f'{name}.png') as image:
        return image.convert('RGB')


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    emblem = load('Emblem')
    portrait = load('Portrait')
    table = load('Table')
    ability = load('Ability')
    feast = load('Feast')
    rows = []

    def atlas(name, size, image, columns=1):
        path = OUT / f'MummysBoy{name.title()}{size}.dds'
        dds(image, path, 'DXT5')
        rows.append(f'    <Row><Atlas>{PREFIX}{name}_ATLAS</Atlas><IconSize>{size}</IconSize>'
                    f'<Filename>{path.relative_to(ROOT).as_posix()}</Filename>'
                    f'<IconsPerRow>{columns}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')

    for size in (256, 128, 80, 64, 45, 32):
        icon = Image.new('RGBA', (size * 2, size))
        icon.paste(build_leader_icon(emblem, size), (0, 0))
        icon.paste(build_leader_icon(portrait, size), (size, 0))
        atlas('ICON', size, icon, 2)
        atlas('TABLE', size, build_leader_icon(table, size))
        atlas('ABILITY', size, build_leader_icon(ability, size))
        atlas('PROMOTION', size, build_leader_icon(feast, size))

    # A channel separation retains the painted gold silhouette as a white
    # template for game-coloured flags, diplomacy rows and minimap icons.
    green = emblem.getchannel('G').point(lambda value: min(255, max(0, (value - 65) * 4)))
    alpha = Image.new('RGBA', emblem.size, 'white')
    alpha.putalpha(green)
    for size in (128, 80, 64, 48, 45, 32, 24, 16):
        atlas('ALPHA', size, alpha.resize((size, size), Image.Resampling.LANCZOS))

    scene = load('Scene')
    dds(ImageOps.fit(scene, (1024, 768)), OUT / 'MummysBoyDawn.dds', 'DXT1')
    dds(ImageOps.fit(scene, (1600, 900), centering=(0.5, 0.27)), OUT / 'MummysBoyLeaderScene.dds', 'DXT1')
    dds(ImageOps.fit(load('Map'), (360, 412), centering=(0.43, 0.5)), OUT / 'MummysBoyMap.dds', 'DXT1')
    (OUT / 'MummysBoyLeaderScene.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<LeaderScene FallbackImage="Art/MummysBoy/MummysBoyLeaderScene.dds" />\n', encoding='utf-8')
    (OUT / 'MummysBoyAtlases.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<GameData>\n  <IconTextureAtlases>\n'
        + '\n'.join(rows) + '\n  </IconTextureAtlases>\n</GameData>\n', encoding='utf-8')


if __name__ == '__main__':
    build()
