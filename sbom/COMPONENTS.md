<!-- Written by sbom/generate.py. Don't edit by hand. -->
# Components

The same list as [mackie-d8b-hdr.arm64.spdx.json](mackie-d8b-hdr.arm64.spdx.json), for reading. It describes the **linux/arm64** container, based on Debian 13.8. [README.md](README.md) explains what it covers.

## This project's own work

| Name | Version | License | Notes |
|---|---|---|---|
| Container setup and QEMU changes |  | GPL-2.0-or-later | This project's own work, apart from the QEMU code quoted in patch_ati.py, which is under QEMU's licenses. |
| Screenshots |  | Not stated | They show Mackie's software, so its owners' rights apply to what they depict. |

## Mackie's software and manuals

Third-party proprietary work, not covered by this project's GPL license. No license or permission to redistribute it is claimed or implied.

| Name | Version | License | Notes |
|---|---|---|---|
| Mackie HDR24/96 OS | 1.4 build 420 | Proprietary, no license found | Install floppies as first downloaded, and a zip of the same floppies. The zip also has a copy of Disk 1 that was modified for this repository (its format option is turned on); the container doesn't use it. Its boot sector code also carries the notice "Copyright (C) 2000 MDI"; who MDI refers to hasn't been established. Where each file came from is in the repository's README. |
| Mackie Digital 8-Bus (d8b) OS | 5.1 build 445 | Proprietary, no license found | Install floppies as first downloaded, and a zip of the same floppies. Its boot sector code also carries the notice "Copyright (C) 2000 MDI"; who MDI refers to hasn't been established. Where each file came from is in the repository's README. |
| Mackie HDR24/96 owner's manual | 820-225-00 Rev. C1 10/02 | Proprietary, no license found | PDF. Where each file came from is in the repository's README. |
| Mackie d8b v5.1 owner's manual | SW0047 Rev. A 5/03 | Proprietary, no license found | PDF. Where each file came from is in the repository's README. |

### Found inside Mackie's software

| Name | Version | License | Notes |
|---|---|---|---|
| SMX real-time kernel | 3.3 | Proprietary, no license found | Identified from text inside the program, not from a supplier's document: MackieOS.EXE and the installer both contain "SMX (R) v3.3 Serial #_____ Copyright (c) 1988-1998 Micro Digital Associates, Inc." That it is the operating system underneath the whole product is inferred. |
| Mackie OS Loader (PME.SYS) | 3.0 | Proprietary, no license found | Identified from text inside the program, not from a supplier's document: PME.SYS contains "Mackie OS Loader v3.0". |
| SciTech Nucleus graphics drivers |  | Proprietary, no license found | Identified from text inside the program, not from a supplier's document: MackieOS.EXE names "SciTech Nucleus" pixel drivers dated May 15 2000, and graphics.bpd carries SciTech's notice. The product version isn't known. |
| zlib | 1.1.2 | Zlib | INFERRED, not confirmed: both installers, and the HDR's MackieOS.EXE, contain the version text "1.1.2" beside zlib's error messages, and the installer data is zlib-compressed. The license is the one zlib is published under; no copy of it was found in the files. |
| Helvetica bitmap fonts | 1.0 | Not stated | Identified from text inside the program, not from a supplier's document: helv11.fnt, helv13.fnt and helv29.fnt carry this notice. No license text was found with them. |
| WinImage self-extractor |  | Not stated | INFERRED, not confirmed: the three d8b .exe downloads are Windows programs that contain the names "WinImage" and "sfx1632s.dll". |
| zlib inflate | 1.1.4 | Zlib | Identified from text inside the program, not from a supplier's document: the d8b .exe downloads contain "inflate 1.1.4 Copyright 1995-2002 Mark Adler". The license is the one zlib is published under; no copy of it was found in the files. |

## The emulator, built from source

| Name | Version | License | Notes |
|---|---|---|---|
| QEMU source | 1:10.0.13+ds-0+deb13u1 | GPL-2.0-only | Debian's copy of the QEMU release, with some bundled firmware removed. Used only while building; not in the image. |
| QEMU (qemu-system-i386, modified) | 10.0.13 | GPL-2.0-only | Compiled in container/Dockerfile from qemu_10.0.13+ds.orig.tar.xz after container/patch_ati.py changed it. Debian's own patches (1:10.0.13+ds-0+deb13u1) aren't applied. The emulator, at /usr/local/bin/qemu-system-i386. Not a Debian package, so scanners that read package lists miss it. The checksum is of the arm64 program file; a rebuild may differ. |
| Berkeley SoftFloat (as modified in QEMU) | 2a | SoftFloat-2a AND BSD-3-Clause AND GPL-2.0-or-later | Compiled into the emulator. Floating-point code in QEMU's fpu/softfloat.c. |
| keycodemapdb | f5772a62ec52591ff6870b7e8ef32482371f22c6 | GPL-2.0-or-later OR BSD-3-Clause | Compiled into the emulator. Key code tables generated from it are compiled in. |
| libvduse |  | GPL-2.0-or-later | Compiled into the emulator. From QEMU's subprojects folder; same version as QEMU. |
| libvhost-user |  | GPL-2.0-or-later | Compiled into the emulator. From QEMU's subprojects folder; same version as QEMU. |

## Debian packages in the container (147)

The license column joins every license named in the package's Debian copyright file, so it can include licenses of parts that aren't installed. Names that aren't standard SPDX names are Debian's; their full texts are in the SPDX file.

| Name | Version | Licenses |
|---|---|---|
| adduser | 3.152 | GPL-2.0-or-later |
| apt | 3.0.4 | BSD-3-Clause AND GPL-2.0-or-later AND MIT AND curl |
| base-files | 13.8+deb13u8 | GPL-2.0-or-later AND verbatim |
| base-passwd | 3.6.7 | GPL-2.0-only AND public-domain |
| bash | 5.2.37-2+b10 | GFDL-1.3-no-invariants-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND BSD-4-clause-UC AND GPL-3-or-later-with-Bison-exception AND Latex2e AND MIT-like AND permissive |
| bsdutils | 1:2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| ca-certificates | 20250419+deb13u1 | GPL-2.0-or-later AND MPL-2.0 |
| coreutils | 9.7-3 | FSFULLR AND GFDL-1.3-no-invariants-only AND GPL-3.0-or-later AND ISC AND BSD-4-clause-UC |
| dash | 0.5.12-12 | BSD-3-Clause AND GPL-2.0-or-later AND public-domain |
| debconf | 1.5.91 | BSD-2-Clause |
| debian-archive-keyring | 2025.1 | GPL-2.0-or-later AND others in its copyright file |
| debianutils | 5.23.2 | GPL-2.0-or-later AND SMAIL-GPL AND public-domain |
| diffutils | 1:3.10-4 | FSFAP AND FSFULLR AND GFDL-1.3-no-invariants-only AND GPL-2.0-or-later AND (GPL-2.0-or-later OR LGPL-3.0-or-later) AND GPL-3.0-or-later AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND GPL-3-or-later-with-autoconf-exception AND GPL-3-or-later-with-texinfo-exception AND public-domain AND X11 |
| dosfstools | 4.2-1.2 | GPL-3.0-or-later AND public-domain |
| dpkg | 1.22.22 | GPL-2.0-or-later AND public-domain-s-s-d |
| fdisk | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| findutils | 4.10.0-3 | (BSD-3-Clause OR GPL-3.0-or-later) AND (BSD-3-Clause OR LGPL-2.1-or-later) AND (BSD-3-Clause OR LGPL-3.0-or-later) AND FSFAP AND FSFULLR AND (FSFULLR OR GPL OR LGPL) AND GFDL-1.3-no-invariants-or-later AND GPL-2.0-or-later AND GPL-3.0-or-later AND (ISC OR LGPL-2.1-or-later) AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-only AND LGPL-3.0-or-later AND GPL-2-or-later-with-Autoconf-data-exception AND GPL-3-or-later-with-Autoconf-data-exception AND GPL-3-or-later-with-Bison-2.2-exception AND GPL-with-automake-exception AND public-domain AND public-domain AND X11 |
| gcc-14-base | 14.2.0-19 | GPL-3.0-or-later WITH GCC-exception-3.1 AND others in its copyright file |
| grep | 3.11-4+b1 | GPL-3.0-or-later |
| gzip | 1.13-1+deb13u1 | GPL-3.0-or-later AND FSF-manpages AND GFDL-1.3-or-later-no-invariant |
| hostname | 3.25 | GPL-2.0-only |
| init-system-helpers | 1.69~deb13u1 | BSD-3-Clause AND GPL-2.0-or-later |
| libacl1 | 2.3.2-2+b1 | GPL-2.0-or-later AND LGPL-2.0-or-later |
| libapt-pkg7.0 | 3.0.4 | BSD-3-Clause AND GPL-2.0-or-later AND MIT AND curl |
| libatomic1 | 14.2.0-19 | GPL-3.0-or-later WITH GCC-exception-3.1 AND others in its copyright file |
| libattr1 | 1:2.5.2-3 | GPL-2.0-or-later AND LGPL-2.0-or-later |
| libaudit-common | 1:4.0.2-2+deb13u1 | GPL-2.0-only AND LGPL-2.1-only |
| libaudit1 | 1:4.0.2-2+deb13u1 | GPL-2.0-only AND LGPL-2.1-only |
| libblas3 | 3.12.1-6 | BSD-3-Clause AND BSD-3-clause-intel |
| libblkid1 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| libbrotli1 | 1.1.0-2+deb13u1 | MIT |
| libbsd0 | 0.12.2-2 | BSD-2-Clause AND BSD-3-Clause AND ISC AND BSD-2-clause-NetBSD AND BSD-2-clause-author AND BSD-2-clause-verbatim AND BSD-3-clause-John-Birrell AND BSD-3-clause-Regents AND BSD-3-clause-author AND BSD-5-clause-Peter-Wemm AND Beerware AND ISC-Original AND public-domain AND MIT |
| libbz2-1.0 | 1.0.8-6 | GPL-2.0-only AND BSD-variant |
| libc-bin | 2.41-12+deb13u6 | (BSD-2-Clause OR GPL-2.0-only) AND BSL-1.0 AND FSFAP AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSD-3-clause-Berkeley AND BSD-3-clause-Carnegie AND BSD-3-clause-Oracle AND BSD-3-clause-WIDE AND BSD-like-Spencer AND CORE-MATH AND Carnegie AND DEC AND GPL-2-or-later-with-link-exception AND IBM AND Inner-Net AND LGPL-2.1-or-later-with-link-exception AND MIT-like-Lord AND PCRE AND SunPro AND Unicode-DFS-2016 AND Univ-Coimbra AND public-domain AND public-domain |
| libc6 | 2.41-12+deb13u6 | (BSD-2-Clause OR GPL-2.0-only) AND BSL-1.0 AND FSFAP AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSD-3-clause-Berkeley AND BSD-3-clause-Carnegie AND BSD-3-clause-Oracle AND BSD-3-clause-WIDE AND BSD-like-Spencer AND CORE-MATH AND Carnegie AND DEC AND GPL-2-or-later-with-link-exception AND IBM AND Inner-Net AND LGPL-2.1-or-later-with-link-exception AND MIT-like-Lord AND PCRE AND SunPro AND Unicode-DFS-2016 AND Univ-Coimbra AND public-domain AND public-domain |
| libcap-ng0 | 0.8.5-4+b1 | GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.1-or-later |
| libcap2 | 1:2.75-10+deb13u1+b3 | (BSD-3-Clause OR GPL-2.0-only) AND (BSD-3-Clause OR GPL-2.0-or-later) |
| libcares2 | 1.34.9-1~deb13u1 | APSL-2.0 AND BSD-3-Clause AND FSFAP AND FSFUL AND FSFULLR AND (ISC OR MIT) AND LGPL-2.1-or-later AND GPL-2-or-later-with-Autoconf-data-exception AND GPL-2-or-later-with-Libtool-exception AND GPL-3-or-later-with-Autoconf-2.0-Archive-exception AND GPL-3-or-later-with-Autoconf-data-exception AND MIT AND X11 |
| libcrypt1 | 1:4.4.38-1 | LGPL-2.1-or-later AND others in its copyright file |
| libdb5.3t64 | 5.3.28+dfsg2-9 | BSD-3-Clause AND (BSD-3-Clause OR Artistic) AND GPL-3.0-only AND (Artistic OR GPL) AND BSD-3-clause-fjord AND GPL AND MIT-old AND Ms-PL AND Sleepycat AND TCL-like AND X11 AND Zlib |
| libdebconfclient0 | 0.280 | BSD-2-Clause AND GPL-2.0-or-later |
| libexpat1 | 2.9.0-1~deb13u1 | MIT |
| libfdisk1 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| libfdt1 | 1.7.2-2+b1 | (BSD-2-Clause OR GPL-2.0-or-later) AND GPL-2.0-or-later AND LGPL-2.1-or-later |
| libffi8 | 3.4.8-2 | GPL-2.0-or-later AND (GPL-2.0-or-later OR LGPL-2.1-or-later OR MPL-1.1) AND GPL-3.0-or-later AND GPL AND public-domain AND MIT AND X11 |
| libgcc-s1 | 14.2.0-19 | GPL-3.0-or-later WITH GCC-exception-3.1 AND others in its copyright file |
| libgfortran5 | 14.2.0-19 | GPL-3.0-or-later WITH GCC-exception-3.1 AND others in its copyright file |
| libglib2.0-0t64 | 2.84.4-3~deb13u5 | (AFL-2.0 OR LGPL-2.1-or-later) AND CC-BY-SA-3.0 AND CC0-1.0 AND (CC0-1.0 OR Mingw-PD) AND FSFULLR AND GPL-2.0-or-later AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND Apache-2.0-with-LLVM-exception AND Iconv-PD AND Janik-permissive AND Kuchling-PD AND Plumb-PD AND Unicode-DFS-2016 AND bzip2-1.0.6 AND cmph AND old-glib-tests AND MIT |
| libgmp10 | 2:6.3.0+dfsg-3 | (GPL-2.0-or-later OR LGPL-3.0-or-later) AND GPL-3.0-or-later AND GPL-3-or-later-with-Bison-exception |
| libhogweed6t64 | 3.10.1-1 | GPL-2.0-only AND GPL-2.0-or-later AND (GPL-2.0-or-later OR LGPL-3.0-or-later) AND LGPL-2.0-or-later AND GAP AND GPL-3-or-later-with-Autoconf-exception AND public-domain AND MIT |
| libicu76 | 76.1-4 | GPL-3.0-only AND MIT |
| liblapack3 | 3.12.1-6 | BSD-3-Clause AND BSD-3-clause-intel |
| liblastlog2-2 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| liblz4-1 | 1.10.0-4 | BSD-2-Clause AND (BSD-2-Clause OR GPL-2.0-or-later) AND GPL-2.0-or-later |
| liblzma5 | 5.8.1-1+deb13u2 | 0BSD AND FSFUL AND FSFULLR AND GPL-2.0-or-later AND LGPL-2.1-or-later AND GPL-3.0-or-later-WITH-Autoconf-exception-macro AND PD AND PD-debian AND noderivs AND none AND permissive-nowarranty |
| libmd0 | 1.1.0-2+b1 | BSD-2-Clause AND BSD-3-Clause AND ISC AND BSD-2-clause-NetBSD AND BSD-3-clause-Aaron-D-Gifford AND Beerware AND public-domain-md4 AND public-domain-md5 AND public-domain-sha1 |
| libmount1 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| libncursesw6 | 6.5+20250216-2 | BSD-3-Clause AND MIT-X11 AND X11 |
| libnettle8t64 | 3.10.1-1 | GPL-2.0-only AND GPL-2.0-or-later AND (GPL-2.0-or-later OR LGPL-3.0-or-later) AND LGPL-2.0-or-later AND GAP AND GPL-3-or-later-with-Autoconf-exception AND public-domain AND MIT |
| libnghttp2-14 | 1.64.0-1.1+deb13u2 | BSD-2-Clause AND GPL-3-or-later-with-autoconf-exception AND all-permissive AND MIT |
| libnode115 | 20.19.2+dfsg-1+deb13u3 | Apache-2.0 AND (Apache-2.0 OR MIT) AND BSD-2-Clause AND CC0-1.0 AND (CC0-1.0 OR BSD-2-clause-holders) AND (GPL-2.0-only OR BSD-3-clause-Intel) AND (GPL-2.0-only OR BSD-3-clause-holders) AND (GPL-2.0-only OR BSD-3-clause-intel) AND ISC AND LGPL-2.1-or-later AND BSD-2-clause-holders AND BSD-3-clause-Google AND BSD-3-clause-Sun AND BSD-3-clause-contributors AND (BSD-3-clause-contributors OR W3C-Test-Suite) AND BSD-3-clause-holders AND BSD-4-clause-author AND GPL3-or-later-with-autoconf-exception AND ISC-no-disclaim AND MIT-X11 AND Python AND unlicense AND MIT AND MPL-2.0 AND curl |
| libpam-modules | 1.7.0-5 | (BSD-3-Clause OR GPL) AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.0-or-later AND BSD-tcp-wrappers AND Beerware AND GPL-3-or-later-with-Bison-exception AND public-domain AND public-domain |
| libpam-modules-bin | 1.7.0-5 | (BSD-3-Clause OR GPL) AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.0-or-later AND BSD-tcp-wrappers AND Beerware AND GPL-3-or-later-with-Bison-exception AND public-domain AND public-domain |
| libpam-runtime | 1.7.0-5 | (BSD-3-Clause OR GPL) AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.0-or-later AND BSD-tcp-wrappers AND Beerware AND GPL-3-or-later-with-Bison-exception AND public-domain AND public-domain |
| libpam0g | 1.7.0-5 | (BSD-3-Clause OR GPL) AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.0-or-later AND BSD-tcp-wrappers AND Beerware AND GPL-3-or-later-with-Bison-exception AND public-domain AND public-domain |
| libpcre2-8-0 | 10.46-1~deb13u3 | BSD-2-Clause AND BSD-3-Clause AND BSD-3-clause-Cambridge-with-BINARY-LIBRARY-LIKE-PACKAGES-exception AND public-domain AND X11 |
| libpixman-1-0 | 0.44.0-3 | MIT AND others in its copyright file |
| libpng16-16t64 | 1.6.48-1+deb13u6 | Apache-2.0 AND (Apache-2.0 OR BSD-3-Clause OR libpng) AND GPL-2.0-or-later AND (GPL-2.0-or-later OR BSD-like-with-advertising-clause) AND libpng AND MIT |
| libpython3-stdlib | 3.13.5-1 | Python-2.0 AND others in its copyright file |
| libpython3.13-minimal | 3.13.5-2+deb13u5 | Python-2.0 AND others in its copyright file |
| libpython3.13-stdlib | 3.13.5-2+deb13u5 | Python-2.0 AND others in its copyright file |
| libreadline8t64 | 8.2-6 | GFDL-1.3-no-invariants-or-later AND GPL-2.0-or-later AND GPL-3.0-only AND GPL-3.0-or-later AND ISC-no-attribution |
| libseccomp2 | 2.6.0-2 | LGPL-2.1-only |
| libselinux1 | 3.8.1-1 | GPL-2.0-only AND public-domain |
| libsemanage-common | 3.8.1-1 | GPL-2.0-only AND LGPL-2.1-or-later |
| libsemanage2 | 3.8.1-1 | GPL-2.0-only AND LGPL-2.1-or-later |
| libsepol2 | 3.8.1-1 | GPL-2.0-only AND GPL-2.0-or-later AND LGPL-2.1-or-later AND Zlib |
| libsmartcols1 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| libsqlite3-0 | 3.46.1-7+deb13u2 | GPL-2.0-or-later AND public-domain |
| libssl3t64 | 3.5.10-1~deb13u1 | Apache-2.0 AND (GPL-1.0-or-later OR Artistic) |
| libstdc++6 | 14.2.0-19 | GPL-3.0-or-later WITH GCC-exception-3.1 AND others in its copyright file |
| libsystemd0 | 257.13-1~deb13u1 | CC0-1.0 AND GPL-2.0-or-later AND LGPL-2.1-or-later AND GPL-2-with-Linux-syscall-note-exception AND public-domain AND MIT |
| libtinfo6 | 6.5+20250216-2 | BSD-3-Clause AND MIT-X11 AND X11 |
| libudev1 | 257.13-1~deb13u1 | CC0-1.0 AND GPL-2.0-or-later AND LGPL-2.1-or-later AND GPL-2-with-Linux-syscall-note-exception AND public-domain AND MIT |
| libuuid1 | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| libuv1t64 | 1.50.0-2 | Apache-2.0 AND BSD-2-Clause AND CC-BY-4.0 AND ISC AND GPL3-or-later-with-autoconf-exception AND MIT |
| libwrap0 | 7.6.q-36 | BSD-3-Clause AND SSH AND TCP-wrappers |
| libxxhash0 | 0.8.3-2 | BSD-2-Clause AND (BSD-2-Clause OR GPL-2.0-or-later) AND GPL-2.0-or-later |
| libzstd1 | 1.5.7+dfsg-1+deb13u1 | (BSD-3-Clause OR GPL-2.0-only) AND MIT AND Zlib |
| login | 1:4.16.0-2+really2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| login.defs | 1:4.17.5-0+deb13u1 | BSD-3-Clause AND GPL-1.0-only AND GPL-2.0-or-later |
| mawk | 1.3.4.20250131-1 | CC-BY-3.0 AND GPL-2.0-only AND X11 |
| media-types | 13.0.0 | ad-hoc |
| mount | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| mtools | 4.0.48-1 | GPL-3.0-only AND GFDL-1.1 |
| ncurses-base | 6.5+20250216-2 | BSD-3-Clause AND MIT-X11 AND X11 |
| ncurses-bin | 6.5+20250216-2 | BSD-3-Clause AND MIT-X11 AND X11 |
| net-tools | 2.10-1.3 | GPL-2.0-or-later |
| netbase | 6.5 | GPL-2.0-only |
| node-acorn | 8.8.1+ds+~cs25.17.7-2 | Apache-2.0 AND BSD-2-Clause AND MIT |
| node-balanced-match | 2.0.0-1 | MIT |
| node-brace-expansion | 2.0.1+~1.1.0-2 | MIT |
| node-cjs-module-lexer | 1.2.3+dfsg-1 | MIT |
| node-corepack | 0.24.0-5 | MIT |
| node-minimatch | 9.0.3-6 | ISC AND MIT |
| node-undici | 7.3.0+dfsg1+~cs24.12.11-1 | BSD-3-Clause AND CC0-1.0 AND (GPL-2.0-only OR BSD-3-Clause-DB) AND Expat-Jsbn AND MIT |
| node-xtend | 4.0.2-3 | MIT |
| nodejs | 20.19.2+dfsg-1+deb13u3 | Apache-2.0 AND (Apache-2.0 OR MIT) AND BSD-2-Clause AND CC0-1.0 AND (CC0-1.0 OR BSD-2-clause-holders) AND (GPL-2.0-only OR BSD-3-clause-Intel) AND (GPL-2.0-only OR BSD-3-clause-holders) AND (GPL-2.0-only OR BSD-3-clause-intel) AND ISC AND LGPL-2.1-or-later AND BSD-2-clause-holders AND BSD-3-clause-Google AND BSD-3-clause-Sun AND BSD-3-clause-contributors AND (BSD-3-clause-contributors OR W3C-Test-Suite) AND BSD-3-clause-holders AND BSD-4-clause-author AND GPL3-or-later-with-autoconf-exception AND ISC-no-disclaim AND MIT-X11 AND Python AND unlicense AND MIT AND MPL-2.0 AND curl |
| novnc | 1:1.6.0-2 | BSD-2-Clause AND CC-BY-SA-3.0 AND MIT AND MPL-2.0 AND OFL-1.1 AND Zlib |
| openssl | 3.5.10-1~deb13u1 | Apache-2.0 AND (GPL-1.0-or-later OR Artistic) |
| openssl-provider-legacy | 3.5.10-1~deb13u1 | Apache-2.0 AND (GPL-1.0-or-later OR Artistic) |
| passwd | 1:4.17.5-0+deb13u1 | BSD-3-Clause AND GPL-1.0-only AND GPL-2.0-or-later |
| perl-base | 5.40.1-6+deb13u1 | BSD-3-Clause AND CC0-1.0 AND FSFAP AND (GPL-1.0-or-later OR Artistic) AND (GPL-1.0-or-later OR Artistic OR Artistic-dist) AND (GPL-1.0-or-later OR Artistic OR MIT) AND (GPL-2.0-or-later OR Artistic) AND Artistic AND Artistic-dist AND BSD-3-clause-GENERIC AND BSD-3-clause-with-weird-numbering AND BSD-4-clause-POWERDOG AND BZIP AND DONT-CHANGE-THE-GPL AND GPL-3-or-later-WITH-BISON-EXCEPTION AND REGCOMP AND SDBM-PUBLIC-DOMAIN AND TEXT-TABS AND Unicode AND MIT AND Zlib |
| python3 | 3.13.5-1 | Python-2.0 AND others in its copyright file |
| python3-bcrypt | 4.2.0-2.1+b1 | Apache-2.0 AND GPL-3.0-or-later |
| python3-certifi | 2025.1.31+ds-1 | GPL-2.0-only AND MPL-2.0 |
| python3-cffi-backend | 1.17.1-3 | MIT |
| python3-chardet | 5.2.0+dfsg-2 | LGPL-2.1-or-later AND non-given-in-english |
| python3-charset-normalizer | 3.4.2-1 | (CC-BY-SA-3.0 OR PUBLIC-DOMAIN) AND MIT |
| python3-cryptography | 43.0.0-3+deb13u1 | Apache AND MIT |
| python3-deprecated | 1.2.18-1 | GPL-3.0-or-later AND MIT |
| python3-idna | 3.10-1+deb13u1 | BSD-3-Clause AND Unicode AND PSF-2.0 |
| python3-jwcrypto | 1.5.6-1.1~deb13u1 | LGPL-3.0-or-later |
| python3-minimal | 3.13.5-1 | Python-2.0 AND others in its copyright file |
| python3-numpy | 1:2.2.4+ds-1 | Apache-2.0 AND (Apache-2.0 OR BSD-3-Clause) AND BSD-3-Clause AND (BSD-3-Clause OR MIT) AND CC0-1.0 AND FSFAP AND MIT AND Zlib |
| python3-numpy-dev | 1:2.2.4+ds-1 | Apache-2.0 AND (Apache-2.0 OR BSD-3-Clause) AND BSD-3-Clause AND (BSD-3-Clause OR MIT) AND CC0-1.0 AND FSFAP AND MIT AND Zlib |
| python3-redis | 6.1.0-2 | MIT |
| python3-requests | 2.32.3+dfsg-5+deb13u1 | Apache AND other |
| python3-typing-extensions | 4.13.2-1 | PSF |
| python3-urllib3 | 2.3.0-3+deb13u2 | MIT |
| python3-websockify | 0.12.0+dfsg1-4+b1 | BSD-2-Clause AND GPL-2.0-or-later AND LGPL-2.0-only AND LGPL-3.0-only AND MPL-2.0 |
| python3-wrapt | 1.15.0-4+b1 | BSD-2-Clause AND PSF-License |
| python3.13 | 3.13.5-2+deb13u5 | Python-2.0 AND others in its copyright file |
| python3.13-minimal | 3.13.5-2+deb13u5 | Python-2.0 AND others in its copyright file |
| qemu-system-data | 1:10.0.13+ds-0+deb13u1 | GPL-2.0-only AND others in its copyright file |
| readline-common | 8.2-6 | GFDL-1.3-no-invariants-or-later AND GPL-2.0-or-later AND GPL-3.0-only AND GPL-3.0-or-later AND ISC-no-attribution |
| seabios | 1.16.3-2 | LGPL-3.0-only AND LGPL-2.0-only AND others in its copyright file |
| sed | 4.9-2+deb13u1 | BSL-1.0 AND GFDL-1.3-no-invariants-or-later AND GPL-3.0-or-later AND ISC AND BSD-4-clause-UC AND pcre AND X11 |
| socat | 1.8.0.3-1+deb13u1 | GPL-3.0-only AND LGPL-2.1-or-later AND GPL-2-with-OpenSSL-exception AND MIT |
| sqv | 1.3.0-3+b2 | LGPL-2.0-or-later |
| sysvinit-utils | 3.14-4 | GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-only AND LGPL-2.1-or-later |
| tar | 1.35+dfsg-3.1 | GPL-2.0-or-later AND GPL-3.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND GPL-3-or-later-with-Bison-exception |
| tzdata | 2026f-0+deb13u1 | public-domain |
| unzip | 6.0-29+deb13u1 | Info-ZIP AND others in its copyright file |
| util-linux | 2.41.5-0+deb13u1 | BSD-2-Clause AND BSD-3-Clause AND BSD-4-Clause AND GPL-2.0-only AND GPL-2.0-or-later AND GPL-3.0-or-later AND ISC AND LGPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSLA AND LGPL AND public-domain AND MIT |
| websockify | 0.12.0+dfsg1-4+b1 | BSD-2-Clause AND GPL-2.0-or-later AND LGPL-2.0-only AND LGPL-3.0-only AND MPL-2.0 |
| zlib1g | 1:1.3.dfsg+really1.3.1-1+deb13u1 | Zlib |

### Bundled inside a Debian package

| Name | Version | License | Notes |
|---|---|---|---|
| pako | 1.0.3 | MIT AND Zlib | JavaScript zlib bundled inside noVNC. noVNC converted it and removed unused parts. |
