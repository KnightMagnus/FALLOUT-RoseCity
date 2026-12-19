#!/bin/bash
# usage: run.sh job... ; each job in its own Blender, log in logs/<job>.txt
B=<project>/tools/Blender/blender.exe; PW=<project>/art/asset_remake/work/export_pipe; L=<project>/art/asset_remake/work/export_pipe/logs
for j in "$@"; do "$B" -b --factory-startup --python-exit-code 1 --python "$PW/models.py" -- $j > $L/$j.txt 2>&1; echo "== $j exit $?"; grep -E "^\[|FAR|Error|File \"|assert" $L/$j.txt | tail -${N:-14}; done
