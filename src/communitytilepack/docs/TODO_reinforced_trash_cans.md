# TODO: reinforced trash cans (user, 2026-11-25)

Add Reinforced versions of our trash cans / bins. None of them has one yet. They shipped before the
"every new container gets a reinforced version" rule, so they're only changed now because the user asked.

Candidates (Community submod):
- `42_community_tk_containers.json`: Yellow Waste Bin, Blue Recycling Bin, Green Recycling Bin,
  Steel Trash Can, White Trash Can, Black Trash Barrel.
- `49_community_tk_dumpsters.json`: Green Dumpster, Red Dumpster (ask whether dumpsters count).
- Check TikiTown and Raven Creek for other trash cans before building.

To check first:
- Normal route: tag the buildables `"reinforce"`, so `counter_variants.add_variants` adds the
  "(Reinforced)" sibling (military-crate cost, capacity 100) and the pick-up no-break list covers it.
- **Trash flag (checked 2026-11-26):** the "Remove All" button that deletes everything inside is vanilla's
  `ISLootWindowObjectControlHandler_RemoveAll` (`client/ISUI/LootWindow/Handlers/RemoveAll.lua`). It shows
  when the object's tile has the property **`IsTrashCan`** and the container isn't empty. On a server it
  also needs the server option **`TrashDeleteAll`** on. The click sends the `object` / `emptyTrash`
  client command.
  - All 6 bins in file 42 (`trash_containers_tk_01_0/2/4/6/8/10`) and both dumpsters in file 49
    (`trash_containers_tk_01_24/48`) already have `IsTrashCan` on their TK tiles, so they already show
    Remove All like Knox's own bins. The Fire Extinguisher Cabinet in file 42 doesn't (it's not a bin).
  - A Reinforced sibling built by `counter_variants` reuses the same tile, so it keeps `IsTrashCan` and
    gets Remove All too.
  - **Decided (user, 2026-11-26): the Reinforced versions must work as trash cans too.** So no tile
    copies: the `"reinforce"` tag on the original sprites is enough. When building, check in game that a
    Reinforced bin shows Remove All and that the button empties it.

- **Dumpsters too (user, 2026-11-26):** the Green and Red Dumpster (file 49) get Reinforced versions as
  well, and they stay trash cans (`IsTrashCan` kept, same as the bins).
  - **Cost 1.5x (user, 2026-11-26; was 2x, changed):** a dumpster is a 2-tile object, so its Reinforced
    cost is **1.5x the military crate's**. Every material and tool amount x1.5, rounded UP to a whole
    number where the crate's amount is odd (assumption: confirm with the user when building). Skills and
    build time stay as the crate's unless the user says otherwise.
  - `counter_variants.add_variants` already gives multi-tile pieces 100 capacity per tile (so 200 for a
    dumpster), but it always copies ONE crate's cost whatever the size. The 1.5x needs its own
    handling, e.g. a per-id cost multiplier for the two dumpster ids. Don't change the cost of the
    existing multi-tile Reinforced counters (out of scope; ask first).
  - Check that the dumpsters' 2-tile layout comes out right in the Reinforced copy (both faces, both
    tiles), and that Remove All works on both halves.
- The dumpsters are multi-tile: check `counter_variants` handles a multi-tile container.
