#!/bin/bash
# Poly Haven (CC0): the field at sunrise, the square at night, cloth, chairs.  bash get.sh <dir>
set -e; D=$1; mkdir -p $D; cd $D; A='Mozilla/5.0 (storiesxray)'; U=https://dl.polyhaven.org/file/ph-assets
for f in HDRIs/hdr/4k/spruit_sunrise_4k.hdr HDRIs/hdr/8k/spruit_sunrise_8k.hdr HDRIs/hdr/4k/vignaioli_night_4k.hdr; do [ -s $(basename $f) ] || curl -sSf --retry 5 -A "$A" -O $U/$f; done
q(){ curl -sSf --retry 5 -A "$A" https://api.polyhaven.com/files/$1; }
q poly_wool_herringbone | python3 -c "
import json,sys;d=json.load(sys.stdin)
for k in ('Diffuse','Displacement'): print(d[k]['2k']['jpg']['url'])" | while read u; do curl -sSf --retry 5 -A "$A" -O "$u"; done
for n in ArmChair_01 Rockingchair_01 painted_wooden_chair_01; do q $n | python3 -c "
import json,sys
n='$n'; d=json.load(sys.stdin)['gltf']['1k']['gltf']; print(d['url'],n+'/'+n+'.gltf')
for k,v in d['include'].items(): print(v['url'],n+'/'+k)" | while read u p; do mkdir -p $(dirname $p); curl -sSf --retry 5 -A "$A" -o $p "$u"; done; done; ls
