#!/bin/bash
# Poly Haven (CC0): the ballroom that lights the cake.  bash get.sh <dir>
set -e; mkdir -p $1; cd $1; [ -s ballroom_4k.hdr ] || curl -sSf --retry 5 -A 'Mozilla/5.0 (storiesxray)' -O https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/ballroom_4k.hdr
