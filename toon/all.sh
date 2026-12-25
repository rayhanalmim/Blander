#!/bin/bash
# bash toon/all.sh OUTDIR W H view "names" background
cd "$(dirname "$0")/.."; for h in ${5:-wexby vale rook}; do node toon/shot.js $h ${4:-full} $2 $3 $1/$h-${4:-full}${6:+-$6}.png $6 & done; wait
