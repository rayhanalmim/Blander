#!/bin/bash
# bash toon/all.sh OUTDIR W H view
cd "$(dirname "$0")/.."; for h in kade zuno jolt; do node toon/shot.js $h ${4:-full} $2 $3 $1/$h-${4:-full}.png & done; wait
