# SPDX-License-Identifier: GPL-2.0-or-later
# Stage 1: QEMU with a more complete ATI Rage 128 (see patch_ati.py)
FROM debian:trixie-slim AS build
RUN sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/debian.sources \
 && apt-get update && apt-get install -y --no-install-recommends dpkg-dev build-essential ninja-build meson \
    pkg-config python3 python3-venv python3-pycotap libfdt-dev libglib2.0-dev libpixman-1-dev libpng-dev \
    zlib1g-dev flex bison ca-certificates bzip2 xz-utils
WORKDIR /src
RUN apt-get source --download-only qemu && mkdir q && tar xf qemu_*.orig.tar.xz -C q --strip-components=1
COPY patch_ati.py ati_pm4.inc /patch/
RUN python3 /patch/patch_ati.py q && sed -i 's/^if unpack_edk2_blobs/if false/' q/pc-bios/meson.build \
 && mkdir o && cd o && ../q/configure --target-list=i386-softmmu --disable-docs --disable-tools \
    --disable-install-blobs --disable-werror --enable-vnc --enable-png >/dev/null \
 && ninja qemu-system-i386 >/dev/null && strip qemu-system-i386

# Stage 2: runtime
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 libpixman-1-0 libpng16-16 libfdt1 \
    seabios qemu-system-data novnc websockify python3 unzip mtools dosfstools fdisk socat tzdata \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/o/qemu-system-i386 /usr/local/bin/
COPY fat12.py unpack.py mkrom.py mkdisk.sh start.sh floppies.sha256 /app/
RUN chmod +x /app/*.sh
CMD ["/app/start.sh"]
