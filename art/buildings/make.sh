#!/usr/bin/env bash
# The Inquisition's buildings with their construction, work and gates (its art/buildings, dow4-factions tools/remake/addstages.sh) into this pack, in gold.
#   art/buildings/make.sh [model ...]          env INQ=<dow4-inquisition> FACTIONS=<dow4-factions>
# In this order: colours, then the pack's tables, models and Army Painter areas, the headquarters' statues (hq.py), the gold of three buildings (buildings.py), heights.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$repo"
export INQ="$(realpath "${INQ:-../dow4-inquisition}")"; F="$(realpath "${FACTIONS:-../dow4-factions}")"; export TOOLS="$F/tools"
all="bld_hq bld_barracks bld_machine_shrine bld_hall bld_librarium bld_teleporter bld_listening_post bld_generator bld_powernode bld_turret bld_bunker"; names="${*:-$all}"
/usr/bin/python3 "$F/tools/remake_colours.py" "$INQ" . $names
for m in $names; do cp "$INQ/out/remake/$m/staged.json" "out/remake/$m/"; done
/usr/bin/python3 "$F/tools/remake/addstages_install.py" . $names
# (hq.py needs Pillow beside Blender: on this machine, not through blender_away.py)
case " $names " in *" bld_hq "*)
    rm -rf out/hq; mkdir -p out/hq
    env -i HOME="$HOME" PATH=/usr/bin:/bin XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" "${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}" -b --python-use-system-env --python-exit-code 3 --python art/hq.py -- \
        "$repo/out/remake/bld_hq/bld_hq.glb" "$repo/out/glb/kit_custodian_guard.glb" "$repo/out/hq" >out/hq/log.txt 2>&1 || { tail -20 out/hq/log.txt; exit 1; }
    grep "^PART" out/hq/log.txt
    # the export writes every joint into every clip: out with those a stage clip does not move
    /usr/bin/python3 -c "import sys; sys.path.insert(0, '$F/tools/remake'); import addstages_install as s; print('joints', s.only_own('out/hq/bld_hq.glb'))" ;;
esac
/usr/bin/python3 art/buildings.py
NOMODEL=1 /usr/bin/python3 "$F/tools/remake/addstages_install.py" .
