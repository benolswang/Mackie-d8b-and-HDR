#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# PRODUCT=hdr|d8b ; disk is kept in /data so projects and settings survive restarts
set -e; D=/data/$PRODUCT.img
[ -f "$D" ] || { echo "First start: building the $PRODUCT disk from the original installers"; /app/mkdisk.sh "$PRODUCT" "$D"; }
python3 -I /app/mkrom.py /tmp/busmaster.rom
ln -sf /usr/share/novnc/vnc.html /tmp/ 2>/dev/null || true
websockify --web /usr/share/novnc 6080 127.0.0.1:5900 >/dev/null 2>&1 &
# guest addresses of the program's own pointer variables (see patch_ati.py)
case "$PRODUCT" in hdr) export MACKIE_POINTER=307cc0,2aed5e;; d8b) export MACKIE_POINTER=31e1e0,2c1dde;; esac
exec qemu-system-i386 -L /usr/share/seabios -L /usr/share/qemu -name "$PRODUCT" -M pc -cpu pentium2,-mtrr -m 128 \
  -rtc base=localtime -drive file=$D,format=raw,cache=writethrough -boot c -option-rom /tmp/busmaster.rom \
  -vga none -device ati-vga,guest_hwcursor=on -global i8042.kbd-throttle=on -nic none -vnc 127.0.0.1:0 -monitor unix:/tmp/mon,server,nowait $QEMU_EXTRA
