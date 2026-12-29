# Walking dreadnoughts from print kits

`achillus` (Contemptor-Achillus, dreadspear) and `telemon` (Telemon: fist, lance, missile pod). Both have an OWN skeleton and own
clips: the Dark Crusade dreadnought rig has its hips at a third of the kit's height and only 7 clips, no spear arm. Every part hangs on one bone.

    ./run.sh build.py achillus [--fast]     # kit -> low mesh, 2048 maps, skeleton (about 2 min; --fast 512, 1 min)
    ./run.sh anim.py achillus               # clips -> out/achillus.glb, prints floor, weapon-through-body and foot checks (30 s)
    SPAN=5.4 CZ=2.2 COLS=2 ./run.sh look.py out/x.png 900 out/achillus.glb rest:0:F melee_1:.46:R

`run.sh` syncs this folder to `$KITHOST:~/.cache/custodes/dread`, waits while a game runs, starts clean Blender and brings pictures back to
`~/.cache/dow4-build/custodes/dread`. `<model>.py` = parts, joints, colours; `<model>_clips.py` = pose tables; units are the kit's mm.

The Telemon's parts lie scattered. `telemon_places.json` (kept here) puts them into a straight figure. How it was made, from the kit's
`Assembly.blend` and posed `Pose.stl`: `posefit.py` (equal pieces by face order), `icp.py`, `icp2.py`, `icp3.py` (closest points; guards and feet
have another size in the pose: 1.112 and .926), then `places.py` (joints, legs and hull straightened). Only needed again to move a part.

`shgrid.py` = grid picture with every connected piece in its own numbered colour, `riginfo.py` / `glbinfo.py` = what is in a rig / GLB.
