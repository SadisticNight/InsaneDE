#!/bin/sh
set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export XDG_RUNTIME_DIR="$d" HOME="$d" XDG_CONFIG_HOME="$d" SDL_VIDEODRIVER=dummy
timeout 70 gdb -nx -batch -ex 'set confirm off' -ex 'set breakpoint pending on' -ex 'set debuginfod enabled off' -ex 'tbreak SDL_Init' -ex run -ex "source $(dirname "$0")/frame-allocations.py" -ex "quit 1" --args "$1" -e /usr/bin/python3 -c 'import os,time
for i in range(180):
 os.write(1,b"\rsteady frame")
 time.sleep(.075)'
