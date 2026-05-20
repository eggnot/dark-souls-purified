# Dark Souls Purified

*Currently in the conceptual/research stage. Some ideas:*
- armor, resistances, and weapon types REALLY matter
- new placements for items, bonfires and enemies (some from other locations)
- bosses are never alone. Similar to O&S every boss now has a buddy
- animation speeds are adjusted so enemies are faster and less familiar

## Tools (usage see below)
- [x] copy AI to another map (copyAI.py)
- [ ] armor / weapon distribution analisus

## The Blinding Velka (lore, by Miss Kwadrat)
*Velka* was quiet for a while, lost in solitude, thinking througth and redefining Sin.

*Gwyn’s* empire was once shiny and bright, but the world is slowly changing. The world is always changing, and *Gwyn* was losing power. Entering the *Kiln of the First Flame* was not self-sacrifice; it was an attempt to keep everything as is — a sacrifice of the future for stability. A nuclear explosion to freeze time and keep his reign forever. But no power is able to keep time from moving upward, and it is a Sin to reject change...

Every failure and unwanted creature was exiled to *Painted World*, outside of *Gwin* perfect order and glory of *Anor Londo*. But one cannot suppress things forever and now it is out and taking over.

*The Goddess of Sin* has finally come to Lordran to "purify" the world by force.

Velka's magic is Occult and Intelligence-based...
> Bird people. They were originally designed as worshippers of the Goddess Velka whose bodies were warped by their devotion...
(Miyazaki)

The Giant Crow is a delivery service.

Possible name: The Sin of the First Flame(?)

## Reasoning
Open world is heresy and a horse is for *Legendary Hero* but not for the *Chosen Undead*. Their fate is to roll, not to ride. Their fate is to struggle, not to sightsee.

*Dark Souls* is exploration with a subtle, handcrafted details. So enemies and items are deeply connected to the level design.

*Fromsoft's* goal for the *Asylum* was a tutorial, but ours is something else, - something for players already familiar with the game.

So, we are limiting ourselves to *Asylum* to make a small mod and test ideas.

## Tools Usage

### copyAI.py
Run this script from the `script` directory containing the unpacked BND folders (use WitchyBND)
- **Copy AI**: `python copyAI.py <ai_id> <dst_map> <src_map>`
- **Delete AI**: `python copyAI.py <ai_id> <map_name> --delete`

for example,
`python copyAI.py 231000 m18_01_00_00 m11_00_00_00` will copy **Demon Crow** AI from **Painted World**(m11_00_00_00) to **Northern Undead Asylum** (m18_01_00_00)
`python copyAI.py 231000 m18_01_00_00 --delete` will delete it