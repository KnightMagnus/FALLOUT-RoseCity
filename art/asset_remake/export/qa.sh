#!/bin/bash
PW=<project>/art/asset_remake/work/export_pipe; o=$1; shift
mkdir -p <project>/art/asset_remake/work/export_pipe/qa
timeout 240 <project>/tools/Blender/blender.exe -b --factory-startup --python-exit-code 1 --python $PW/qa.py -- $PW/qa/$o.png "$@" </dev/null 2>&1 | grep -E "^QA|MISSING|Error|File \""
