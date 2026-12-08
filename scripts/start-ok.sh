#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh run.sh --vfs examples/demo.csv --prompt '>' --script examples/basic.cmd
