#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if sh run.sh --vfs examples/demo.csv --prompt '!' --script examples/error.cmd
then
    exit 1
else
    test "$?" -eq 1
fi
