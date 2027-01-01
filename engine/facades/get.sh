#!/bin/bash
# Poly Haven (CC0): siding, peeling paint, plywood, slates, asphalt, grass, paving and two skies.  bash get.sh <dir>
set -e; D=$1; mkdir -p $D; cd $D; A='Mozilla/5.0 (storiesxray)'
for f in kloofendal_48d_partly_cloudy_puresky belfast_sunset_puresky; do [ -s ${f}_4k.hdr ] || curl -sSf --retry 5 -A "$A" -O https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/${f}_4k.hdr; done
for t in wood_peeling_paint_weathered weathered_planks plywood roof_slates_02 asphalt_02 leafy_grass concrete_pavement brown_planks_09; do [ -s $t.ok ] || { curl -sSf --retry 5 -A "$A" https://api.polyhaven.com/files/$t | python3 -c "
import json,sys;d=json.load(sys.stdin)
for k,o in (('Diffuse','diff'),('Displacement','disp')): print(d[k]['2k']['jpg']['url'],'$t'+'_'+o+'.jpg')" | while read u p; do curl -sSf --retry 5 -A "$A" -o $p "$u"; done; touch $t.ok; }; done; ls -la
