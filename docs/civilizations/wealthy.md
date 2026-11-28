# The Wealthy of Una Court

[Civilization roster](../../README.md#civilization-roster) · [Installation](../../README.md#installation)

<img src="art/wealthy.jpg" alt="Trent reclining on a gilded throne in his palace" width="640">

The Wealthy of Una Court funds infrastructure and city-state alliances through treasury audits and upgraded buildings. It starts with a standard Settler and Warrior and is human-playable only.

## Unique ability (UA) · Cheating the Centrelink System

At each audit, the game ranks all living foreign majors you've met by their current treasury and considers the **richest third**, rounded up. Up to **two** of those civilizations qualify if they have **at least 500 Gold and +10 Gold per turn (GPT)**. Donors can be at war with you.

1. Each donor transfers **5% of its current treasury** immediately.
2. On each of your next **five turns**, it transfers **20% of its current positive GPT**.
3. Each payment rounds down and is capped at the donor's available treasury. For example, a donor with 1,000 Gold and a steady +35 GPT pays 50 Gold upfront and 7 per installment, for 85 Gold total if its treasury can cover the full amount.

A turn with zero or negative donor GPT still counts toward the five installments. Eliminated donors stop paying. The amount you receive matches the amount the donor loses.

| Game speed | Audit interval | Installment period |
| --- | ---: | ---: |
| Quick | 17 turns | 5 turns |
| Standard | 25 turns | 5 turns |
| Epic | 38 turns | 5 turns |
| Marathon | 75 turns | 5 turns |

The ability also doubles the eligible benefits of **Enhanced Centrelink** below.

## Unique buildings (UBs)

| Icon | Unique content | Effects |
| --- | --- | --- |
| <img src="art/centrelink.png" alt="Centrelink icon" width="64"> | **Enhanced Centrelink** · Bank | Doubles the shared Centrelink's positive yields, yield modifiers, local Happiness, Merchant capacity and Gold earned as the recipient of a trade route. Local Happiness is **+2**. The building keeps Centrelink's costs, maintenance, prerequisites, penalties and incoming route target bonus. |
| <img src="art/una-court-palace.png" alt="3 Una Court Palace icon" width="64"> | **3 Una Court** · Palace | Retains the normal Palace benefits and follows the current Capital. Adds **+1 empire Happiness and +2 GPT per era level**, from **+1/+2 in Ancient** to **+8/+16 in Information**. Each new tier replaces the previous tier. |

For the National Wonder also named **3 Una Court**, see [Ultimate Possession](ultimate-possession.md).

## Playing Wealthy

Explore early to meet potential donors. Research Banking to unlock Enhanced Centrelink, and use audit payouts for infrastructure or city-state alliances. Diplomatic Victory fits the economy well, while city growth from the Palace allowance can help a Science Victory.

See [Wealthy implementation and testing](../../WEALTHY_TESTING.md) for save behavior, Community Patch Happiness handling and the in-game checklist.
