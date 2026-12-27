#!/bin/bash
set -euo pipefail
test -n "${FAKEROOTKEY:-}"
test "$(id -u)" = 0
# fakeroot defaults untracked owners to root. Restore special modes
# in the filesystem image only, never on the host.
"$1" root preview.sq -noappend -no-xattrs -no-progress -comp zstd -Xcompression-level 5 -b 1048576 -processors 8 \
    -p 'usr/lib/dbus/dbus-daemon-launch-helper m 4750 0 81' \
    -p 'usr/bin/busybox m 4755 0 0' -p 'usr/cache/shadow m 0000 0 0'
