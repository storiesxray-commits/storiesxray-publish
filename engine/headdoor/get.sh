# CC0 head (MakeHuman base mesh) -> distance grid; run inside an empty work folder that has takes/
set -e; S="$(cd "$(dirname "$0")" && pwd)"; cp "$S"/*.py "$S"/*.c .; mkdir -p mh; B=https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data
curl -sSf -o base.obj $B/3dobjs/base.obj; for t in macrodetails/caucasian-female-young expression/units/caucasian/eye-left-closure expression/units/caucasian/eye-right-closure; do curl -sSf -o mh/$(basename $t).target $B/targets/$t.target; done
python3 mesh.py; gcc -O3 -march=native -ffast-math sdf.c -o sdf -lm; ./sdf; gcc -O3 -march=native -ffast-math -fopenmp head.c -o hd -lm; python3 pre.py
