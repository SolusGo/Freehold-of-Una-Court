# The Sovereign Household of Trent

Trent, Mummy's Little Boy is the ninth civilisation in the Una Court collection. It can be selected for either a human or an AI slot. It uses an ordinary start and shares the collection's Community Patch v151 dependency, mod GUID and version.

## Dinnertime!

After founding a Capital, open **Dinnertime!** above the map and confirm the call. All eligible units are considered, including healthy units and units on other continents. Successfully recalled units stay on their original objects and recover to full Health. A unit that cannot be placed keeps its HP. The cooldown starts only if at least one unit succeeds.

| Speed | Cooldown |
| --- | ---: |
| Quick | 5 turns |
| Standard | 7 turns |
| Epic | 10 turns |
| Marathon | 20 turns |

Custom speeds scale the Standard cooldown using Training speed and round to the nearest turn with a minimum of one. The feast lasts through the turn of activation and the following turn. With The Dining Table! in the current Capital, it lasts just the activation turn. Save data records the next eligible turn per player and the absolute expiration turn per recalled unit. Later building sales or Capital changes have no effect on an existing feast.

## Buildings

| Building | Verified BNW / CP v151 data |
| --- | --- |
| **Centrelink** | The collection's existing `BUILDING_UNA_CENTRELINK`. Replaces the Bank at Banking. Costs 200 Production and requires a Market in the city. No maintenance or Faith cost. Gives +2 Gold, +25% Gold, one Merchant slot, +1 local Happiness, +1 trade-route recipient Gold and +1 trade-route target Gold. The game applies its normal speed modifiers. |
| **The Dining Table!** | Replaces the Granary at Pottery. Costs 60 Production and 1 Gold maintenance. Gives +3 Food, +1 Food each from Wheat, Bananas and Deer, and enables Food trade routes. Other Granary properties and related BNW/CP building rows are inherited from the active database. Growth flavour increases by 6. |

The original Centrelink uses `ART_DEF_BUILDING_BANK`, `UNA_CENTRELINK_ATLAS` and portrait 0. Its yields, prerequisite and Happiness are database effects. Its Food counterpart shortens the feast only in the current Capital and has a minimum of one turn. More Dining Tables still contribute their ordinary Food. The Household AI values Growth and Defence at 10 and gets the Dining Table's increased Growth weighting through the native city production AI.

## CP v151 implementation

The target is the [Community Patch v151 source revision](https://github.com/LoneGazebo/Community-Patch-DLL/tree/aefacbf1b24a27aa42dc50b4283420a999f7fded). The installed CP manifest and schema were checked separately.

- `CvLuaUnit.cpp` exposes `SetXY(x,y,group,update,show,checkPlotVisible)`, `CanMoveThrough(plot)` and `CanMoveOrAttackInto(plot,declareWar,destination)`. The two latter flags are integers in the Lua binding. `CvUnit::setXY` takes a recalled embarked unit out of embarkation when it lands. The code retains the unit's ID, XP, name, ScriptData, charges and promotions. The engine resets fortification when a unit changes plots. The module clears active automation and mission queues through `DoCommand` after verifying the final coordinates.
- A single wrapped-map breadth-first search collects the Capital and rings through radius 10. The plan sorts by priority and stable unit ID, reserves based on projected occupancy, and rechecks occupants, territory, domain and native movement at execution. One retry pass can use spaces opened by later recalls. Ground units land on dry plots. Ships go to owned water, and a ship already in a valid home port can remain there. Ordinary civilian slots use conservative single occupancy. Goody huts, camps, combat plots and plots with units from other owners are excluded.
- City-based aircraft use owned city plots with the stock CP air-slot calculation from `BASE_CITY_AIR_STACKING`, local/global building modifiers, active policy modifiers and `CountNumAirUnits`. Direct city-to-city placement permits unlimited range while respecting capacity. The active ruleset is CP-only. Vox Populi event-choice changes to air capacity fall outside this calculation. Carrier aircraft and loaded transports stay in place. So do busy units, trade units, and unsupported extra domains. Ordinary aircraft, guided missiles and nuclear aircraft are eligible for owned city slots.
- `CanStartMission(owner, unitID, missionID)` is a native TESTALL in `CvUnitMission::CanStartMission`. The feast vetoes active missions and permits Skip. The gameplay module also uses `CanDoCommand`, `CanMoveInto`, `UnitCanPillage`, `CanHaveAnyUpgrade`, `PlayerCanGiftUnit` and `PlayerCanDisbandUnit`. The move event applies to DLL units configured to emit it. Movement is set to zero immediately and on affected turns. CP's native ranged/air attack eligibility checks movement through `isOutOfAttacks`. `UnitCanRangeAttackAt` is a permissive TESTANY extension in this revision, so the module does not use it as a veto.
- `PlayerDoTurn` runs after unit movement restoration at the prior turn's end and before the incoming turn's unit AI. It processes expiry and the AI decision. `UnitPrekill` clears indexed records, `UnitConverted` follows the native replacement and retains its deadline, and `UnitSetXY` keeps a forcibly displaced unit suppressed during its owner's active turn. `LoadScreenClose` reads the recorded state again. Both feast promotions also have native durations for older scripted possession paths that copy promotion flags rather than invoking native `UnitConverted`. In that case the copied flag can age from the copy turn under the native fallback. Ordinary enemy capture can destroy and replace a civilian through the base game's capture rules. Gifting, upgrade and disband are vetoed while feasting.
- Both UI confirmation and AI call the same activation path. The AI checks once per eligible player turn. It weighs nearby pressure against defenders and estimated Capital survival, or seeks to save critically wounded forces while at war. Preservation needs at least four military units, at least 40% at roughly 35% HP or less, sufficient successful placements, and at least one critically wounded unit in danger. Veteran injuries and a shorter feast help the decision. A promising siege or a nearby opportunity for Settlers discourages recall.

The stock DLL can make involuntary moves, apply combat and terrain damage, and passively intercept as usual. Scripted moves issued through a third-party mod's raw Lua mutation APIs are outside the game's player-action guards. The collection specifies single player, and multiplayer and hotseat were not tested. On Marathon, the one-turn Capital feast makes defensive full-army healing substantially cheaper in tempo. In playtesting, watch how often besieged capitals cycle defenders at the 20-turn interval.

## Verification

`python Tools/package_mod.py --package` prepares the existing version 3 collection. `python Tools/validate_mummys_boy.py` checks its project and manifest, DDS assets, SQL activation order, Centrelink row preservation and Granary inheritance. The SQL checker uses a read-only source database and installed schema. `python Tools/test_mummys_boy.py` uses Lupa with Lua 5.1 to exercise gameplay without a running game.

| Engine test to run in a fresh CP-only game | Expected result |
| --- | --- |
| Open Ancient on each supported speed. Before founding, hover the ability. Found the first city, open confirmation, cancel, then accept. | No Capital tooltip before founding. Mummy's House appears first. The button unlocks immediately after founding. Cancel changes no units or cooldown. |
| Place healthy and damaged military units at home and overseas, include one with a custom name and veteran promotions, and assign a queued march. | Both healthy and damaged units can return. Successful units keep identity and heal fully, with their orders cleared. |
| Recall 50 and 200 units, first with room and then with the Capital's area saturated or blocked, including a rival unit in owned territory. | Stable order, short processing time, legal occupancy and no HP changes on skips. With zero successes the cooldown stays ready. |
| Try Workers, Settlers, a Great Scientist and a Missionary. Attempt build, settle, discover and spread via buttons and hotkeys, with some units automated. Try melee, ranged, air attack, nuclear strike, rebase, pillage, embark, upgrade, gift and delete. | Active actions stay disabled throughout the feast. A defender can still be attacked and use ordinary defensive combat. |
| Try ships with a coastal and inland Capital. Recall an embarked unit, a city fighter, a bomber and missiles into cities with varied Air Capacity. Include a loaded carrier and active trade route. | Dry-land arrivals disembark. Ships use legal owned water or stay put. Aircraft stay within capacity. Carrier, cargo and active trade state remain intact. |
| Activate with zero Capital Dining Tables, then with one. Repeat with Dining Tables only outside the Capital. Sell or capture a Dining Table after activating. | The recorded feast expires at T+2 or T+1 as applicable. Unit actions return on that turn. Non-Capital copies and later changes never alter the recorded date. |
| Save on the activation turn and on the following turn. Reload at both points. Move the Capital by capture. Kill a recalled unit and create more units until IDs recycle. | Cooldown and feast resume at the saved values. Later recall uses the current Capital. The unit's replacement has no stale feast. |
| Add the other Trent civilisations, two Household slots and non-Trent rivals in a 34-major simulation. Observe AI under a losing invasion, a capital attack, and a winning enemy-capital siege. | Only Household activates, player cooldowns are separate, and AI generally preserves armies or defends the Capital while retaining advantageous sieges. |
| View the civilisation selection, Dawn of Man, Civilopedia, leader screen, building icon, promotion flags and minimap. Inspect Centrelink in a city and compare to Freehold's. | Icons and static leader art render at the correct sizes, English text appears, and Centrelink matches the shared definition. |

Original Household artwork includes the emblem and its flag mask, leader portrait, Dawn of Man and static diplomacy scene, map, Dining Table, ability icon, and feast cloche. The generated leader artwork uses the pack's established Trent portrait as the reference. The project registers the runtime textures and the existing Centrelink atlas. The source PNGs are retained for reproducible DDS builds.
