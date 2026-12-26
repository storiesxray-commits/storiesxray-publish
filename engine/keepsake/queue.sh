cd /tmp/w69; P=/opt/rt/bin/python
$P globeshots.py run g09 g11 g16 g17
touch done_globes
$P open69.py run
$P shots69.py run s19 s21 s29
touch done_all
