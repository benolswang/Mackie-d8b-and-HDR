#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# mkdisk.sh hdr|d8b OUT.img : builds a bootable disk from Mackie's own install floppies in /originals
set -e -o pipefail; export MTOOLS_SKIP_CHECK=1
T=$(mktemp -d); trap 'rm -rf $T' EXIT; mkdir $T/z $T/C; cd $T
case $1 in
 hdr) Z=Mackie_HDR2496_OS_1.4_build420.zip; N=(HDR420D1.img HDR420D2.img)
      INI=System/hdr.ini; CFG='dspport:1 controlport:0 serial:off midi:off 9pin:off fpga:fpga_HDR.c dsp:dsp_HDR.c';;
 d8b) Z=Mackie_d8b_OS_5.1_build445.zip; N=(d8b51_build445_disk1.img d8b51_build445_disk2.img d8b51_build445_disk3.img)
      INI=system5/D8B5.ini; CFG='dspport:1 controlport:0 serial:off midi:off';;
 *) echo "unknown product $1"; exit 1;;
esac
# the floppies come from the zip, or from loose images in floppy_images/
if [ -f "/originals/$Z" ]; then unzip -q "/originals/$Z" 'floppy_images/*' -d z; else mkdir z/floppy_images; fi
F=(); for f in "${N[@]}"; do i=z/floppy_images/$f
  [ -f "$i" ] || cp "/originals/floppy_images/$f" "$i" 2>/dev/null || { echo "Missing $f. Put $Z in the repository folder, or put your own floppy images in its floppy_images folder."; exit 1; }
  (cd z/floppy_images && grep " $f\$" /app/floppies.sha256 | sha256sum -c --quiet -) || { echo "$f is not the expected version (see container/floppies.sha256)."; exit 1; }
  F+=("$i"); done
n=0; D=(); for f in "${F[@]}"; do n=$((n+1)); python3 -I /app/fat12.py "$f" d$n >/dev/null; D+=(d$n/DISK$n.IMG); done
python3 -I /app/unpack.py C "${D[@]}" >/dev/null
# the one configuration change: Mackie's own switch for running without the hardware
tr ' ' '\n' <<<"$CFG" | sed 's/$/\r/' > C/$INI
python3 -I - "${D[@]}" <<'P'
import sys,struct
d=b''.join(open(f,'rb').read() for f in sys.argv[1:]); j=d.rindex(b'H\0\x0f\x80\x0a\0\0\0C:\\PME.SYS')+20
t,l=struct.unpack_from('<HI',d,j+2); assert t==0x8011; open('PME.SYS','wb').write(d[j+8:j+8+l])
P
truncate -s 6G disk; echo '63,,c,*' | sfdisk -q --force disk 2>/dev/null
mkfs.fat -F32 -s 8 -g 255/63 -h 63 --offset 63 disk $(( ($(stat -c %s disk)/512-63)/2 )) >/dev/null
I=disk@@32256; mcopy -i $I PME.SYS ::PME.SYS; mcopy -i $I C/MackieOS.EXE ::MACKIEOS.EXE
for f in C/*; do [ "$(basename "$f")" = MackieOS.EXE ] || mcopy -s -i $I "$f" ::; done
python3 -I - <<'P'
# boot code: Mackie's MBR and FAT32 boot sector, both embedded in MackieOS.EXE
e=open('C/MackieOS.EXE','rb').read()
a=e.index(b'\xfa\x33\xc0\x8e\xd0\xbc\x00\x7c\x8b\xf4\x50\x07'); b=e.index(b'\xeb\x34\x90MSDOS5.0',a)
k=e.index(b'\xfa\xfc\xb8\x00\x08\x8e\xc0\x33\xc0')-0x5a; t=bytearray(e[k:k+512]); assert t[:2]==b'\xeb\x58' and t[510:]==b'\x55\xaa'
with open('disk','r+b') as f:
    f.write(e[a:b]); f.seek(32256); s=f.read(512); t[3:0x5a]=s[3:0x5a]
    for n in (0,6): f.seek(32256+n*512); f.write(t)
P
cp --sparse=always disk "$2.tmp"; mv "$2.tmp" "$2"
