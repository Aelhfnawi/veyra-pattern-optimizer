# Veyra party pattern search

Searches every rotation of 1 to 6 different skills containing Slash for a Grand Mage, with Astral Cataclysm as a priority rule.

Run: `python veyra_sim.py veyra_pvp_logs.json` (the log path is optional).

## Recommended pattern
- Target: Lowest HP
- Priority: Enemies alive at least 2 -> Astral Cataclysm
- Rotation: Meteor Sigil, Slash, Elemental Dominion (slots 4-6 empty)

## Apply it in game
Open the party Attack Pattern panel, paste `apply_pattern.js` into the browser console, check the form, then save.

## Evaluation
| Metric | Value |
|---|---|
| Modelled damage per turn (1 = one Slash) | 11.4 to 11.55 |
| Previous stopgap, same model | 10.2 to 10.6 |
| Charge updates matching the log | 551/551 |

Only the charge rule is validated against the log. Damage is not.

## Assumptions
- Astral: 28x primary (from other players' casts) plus 0.6x of that as splash.
- Meteor explosion: 6x (estimated from the log). Power Slash: 12x.
- Dominion's +20% covers your next 2 turns.
- You survive 8 to 25 turns. Enemy damage, kills, shields and crits are not modelled.
- Rotation skipping is unknown, so two readings are tested.
