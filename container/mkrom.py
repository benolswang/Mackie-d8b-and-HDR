# SPDX-License-Identifier: GPL-2.0-or-later
# mkrom.py OUT : option ROM that enables I/O + bus mastering on the PIIX3 IDE function (00:01.1), as a period BIOS did
import sys
c=bytes.fromhex('66b804090080 baf80c 66ef bafc0c ed 83c805 ef cb'.replace(' ',''))
r=bytearray(b'\x55\xaa\x01'+c); r+=bytes(512-len(r)); r[511]=(-sum(r))&255; open(sys.argv[1],'wb').write(r)
