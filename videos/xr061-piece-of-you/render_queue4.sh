#!/bin/bash
# xr061 round 3 (after review 827): brain with lobes + Sylvian fissure, one tissue material, points set in the tissue,
# shelf with clearly lit/dark samples (all lit before '63%'), 12 spp against colour noise in the folds; tube label.
cd "$(dirname "$0")/../.."
export XRB_NOHAZE=1
echo "$(date -u +%H:%M:%S) start k5"; XRB_SHUTTER=0.5 python3 engine/blender/anim.py chimera:anim_k5 out/anim/k5 30 4.5 0.6 12 > out/anim/k5.log 2>&1
echo "$(date -u +%H:%M:%S) start k789"; XRB_SHUTTER=0.5 python3 engine/blender/anim.py chimera:anim_k789 out/anim/k789 30 12.9 0.6 12 > out/anim/k789.log 2>&1
echo "$(date -u +%H:%M:%S) done"
