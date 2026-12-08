#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for image in minimal files demo; do
    if sh run.sh --vfs "examples/$image.csv" --prompt '!' --script examples/vfs.cmd
    then
        exit 1
    else
        test "$?" -eq 1
    fi
done
