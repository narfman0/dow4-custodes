# From print kit to game model

Sculpts, rigs, bakes and finished models are not in this repository (`CREDITS.md` names the makers). What is here rebuilds them.

1. Kits: `KIT_ARCHIVES=<folder with the kit zips> python3 pull.py [folder ...] | tar xz -C kits` unpacks only the parts used. `kits/sos1`: `obj2stl.py` joins the pieces of
   `vigilator5fixed.obj`, `turn.py` stands it up and doubles it to `sister.stl`.
2. Rigs: `rigs/` = `grey_knight`, `purifier`, `purgation`, `terminator` (from `dow4-inquisition/out/glb`), `prosecutor`, `vigilator`
   (this pack's own base conversion, `pack/sources.json`), `bld_hq` (`out/remake`).
3. Figures: `b.sh fit_human.py -- <model> [--fast]`, tables in `kits.py`. Build `custodian_guard` first: others borrow its firing clip. Read
   joints off `grid.py`, `slices.py`, `shells.py`; judge with `look.py -- out.png 600 out/<model>.glb <clip:moment[:view]>...`.
   `vigilator_leader` and `prosecutor_leader` wear another kit's helmet without a neck, and the kit of `sagittarum` has a hollow collar: after
   every build of theirs run `neck.py` on the GLB (command lines in its header), else the helmet floats.
   Then `figure.py`, no Blender needed, on every build of these:
   - `figure.py mirror` for `custodian_sentinel`, `sentinel_leader`, `vigilator`, `vigilator_leader`, `knight_centura` (`mirror=True`): weapon in the right
     hand, as the game's units hold it. In paired moves the plugin turns their limbs like the donor's, and the shield did the cutting.
   - `figure.py legs <sentinel> move_run_1 kit_custodian_guard.glb run_stormbolter_1 <out> .07` and `figure.py legs <sister> run kit_prosecutor.glb move <out>`
     (Vigilators, Knight-Centura): the longer run of another figure, trunk and weapon as before. 2.4 to 2.6 steps a second instead of 4.4 to 4.6.
   - `figure.py grip` for everything on the Grey Knight's skeleton (Guard, Wardens, Venatari, Shield-Captain, Trajann and their leaders): the spear stays
     in the fist in the strikes; the forearm was drawn out to it.
   - `figure.py seat <sagittarum> .08 <out>`, then `figure.py wrist <out> melee_attack_2 idle_firing_psycannon <out>`, soldier and leader: fist and gun sit on the
     cuff, and the long gun no longer goes into the ground in the strike. `tools/muzzles.py --write` of dow4-factions afterwards.
   - A changed clip table (`dreads/*_clips.py`) comes into a finished figure with `figure.py clip`.
4. Vehicles `vehicles/`, dreadnoughts `dreads/` (own README): own skeletons and clips.
5. Into the pack: `install.py <model>` (copies the model, sets clips and height in `mapping.json`, writes the Army Painter areas).
   A figure built anew needs its Army Painter areas anew as well, they lie elsewhere in the picture then: `install.py --paint <model> <share.npy>`
   makes only that file. With the old one the figure is blotchy in every scheme but the first (the Sagittarum of 2026-12-31).
6. Feet: `footspeed.py` measures the ground speed of the move clips; the values go into `MOVE` in `kits.py`.
7. Buildings: `remake_colours.py`, then `hq.py` (statues) and `buildings.py` (gold). Badge: `badge.py`.
8. Another weapon without the kits: `swap_arm.py <body.glb> <arm.glb> <out.glb>` puts the right arm and weapon of one finished figure on another.
   `--paint <body.paint> <arm.paint> <out.paint>` does the same with the Army Painter areas; do it again when either figure's areas change.
