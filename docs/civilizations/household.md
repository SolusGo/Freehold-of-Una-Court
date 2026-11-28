# The Sovereign Household of Trent

[Civilization roster](../../README.md#civilization-roster) · [Installation](../../README.md#installation)

<img src="art/household.jpg" alt="Trent welcomes guests to a feast in the Household dining hall" width="640">

Trent, Mummy's Little Boy can bring units home from overseas, restore an injured army and reinforce a threatened Capital. The Household starts with a standard Settler and Warrior and can also appear as an AI opponent.

## Unique ability (UA) · Dinnertime!

After founding your Capital, open **Dinnertime!** above the world map and confirm the recall. Eligible units from anywhere on the map attempt to return to your current Capital and valid owned plots within **10 tiles**. Successful arrivals recover to **full Health**, keeping their identity, experience and promotions. Their queued orders clear.

- Land units arrive on dry land. Ships need suitable owned water or a valid home port. City-based aircraft use available air slots in owned cities within 10 tiles of the Capital.
- Busy units, trade units, cargo and loaded transports stay in place. Units without a valid destination stay where they are and keep their current Health.
- The cooldown starts only when at least one unit returns.

Recalled units receive **The Fine Feast from Mummy** and can defend themselves during the feast. Active duties such as movement, attacks, construction and settling resume **two turns after recall**, or **the next turn** if **The Dining Table!** is in the current Capital when you call them home.

| Game speed | Dinnertime! cooldown |
| --- | ---: |
| Quick | 5 turns |
| Standard | 7 turns |
| Epic | 10 turns |
| Marathon | 20 turns |

## Unique buildings (UBs)

| Icon | Unique content | Effects |
| --- | --- | --- |
| <img src="art/centrelink.png" alt="Centrelink icon" width="64"> | **Centrelink** · Bank | Available at Banking in cities with a Market. Retains the Bank's normal benefits and adds **+1 local Happiness**. |
| <img src="art/dining-table.png" alt="The Dining Table icon" width="64"> | **The Dining Table!** · Granary | Available at Pottery. With Community Patch v151 it costs **60 Production** and **1 Gold** in maintenance, and gives **+3 Food total**, **+1 Food** from each Wheat, Bananas and Deer tile, and access to Food trade routes. A copy in the current Capital shortens the feast from **two turns to one**. |

## Playing the Household

Build The Dining Table! early in the Capital and leave room for units to land nearby. Call Dinnertime! when it can save injured veterans or fill the line around a threatened Capital. Factor in the loss of forward positions and the time it will take to move recalled forces back to the front.

See [Household implementation and testing](../../MUMMYS_BOY_TESTING.md) for air and naval placement, save behavior and AI decisions.
