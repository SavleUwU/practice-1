#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for image in minimal files demo; do
    sh run.sh --vfs "examples/$image.csv" --prompt '>' --script examples/basic.cmd
done
