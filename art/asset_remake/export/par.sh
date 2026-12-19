#!/bin/bash
# run jobs three at a time
printf '%s\n' "$@" | xargs -P 3 -I{} ./run.sh {}
