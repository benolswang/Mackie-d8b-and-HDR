# Mackie d8b and HDR in a browser

Run the original software from two discontinued Mackie products without their hardware:

- **Digital 8•Bus (d8b)**, a digital mixing console, OS 5.1 build 445
- **HDR24/96**, a 24-track hard-disk recorder, OS 1.4 build 420

This isn't a remake. Mackie's own programs and real-time operating system run unmodified inside an emulated PC, and you use their screens from a web browser.

| d8b | HDR24/96 |
|---|---|
| ![The d8b Fat Channel window, with equalizer, compressor and gate](screenshots/d8b-5.1-fat-channel.png) | ![The HDR24/96 track window with the File menu open](screenshots/HDR-1.4-in-use.png) |

## Quick start

You need [Docker](https://docs.docker.com/get-started/get-docker/) with Compose.

```bash
git clone https://github.com/benolswang/Mackie-d8b-and-HDR.git
cd Mackie-d8b-and-HDR/container
docker compose up -d
```

The first start compiles the emulator, which takes several minutes. After that, open:

- d8b: http://localhost:6082/vnc.html?autoconnect=1&resize=scale (click **Cancel** for demo mode)
- HDR: http://localhost:6081/vnc.html?autoconnect=1&resize=scale (click **Continue** on the alert)

To stop both, run `docker compose stop`. [container/README.md](container/README.md) covers the clock's time zone, saved work and how the emulation works.

## What works and what doesn't

- Menus, windows, faders and typing work, and saved HDR projects survive a restart.
- **There is no audio.** The DSP cards, converters and control surfaces aren't emulated, so nothing plays, records or meters.
- **d8b runs in Mackie's own demo mode**, which lasts 7 minutes per start. This project doesn't bypass the authorization, and won't.
- Each product keeps about one processor core busy while it runs.
- It has only been tested on an Apple silicon Mac. Other computers that run Docker may work.
- The viewer has no password. It's reachable only from your own computer, so don't expose its ports to a network.

## What's in this repository

| Path | Contents |
|---|---|
| `container/` | The emulator setup: this project's own work |
| `sbom/` | [Software bill of materials](sbom/README.md): every component and its license |
| `*.zip`, `original source/` | Mackie's installers and owner's manuals |
| `screenshots/` | Pictures of both products running |

You can also use your own copies of the installers. Put the raw 1.44 MB floppy images in a folder named `floppy_images` at the top of the repository, using the names in [container/floppies.sha256](container/floppies.sha256). Each image is checked against that list before use.

### Where Mackie's files came from

| File | Source |
|---|---|
| `original source/HDR1_4B420.hqx` | sonido-7.com, through the [Internet Archive](https://web.archive.org/web/20251028104812/https://www.sonido-7.com/d8b/files/HDR/HDR1_4B420.hqx) |
| `original source/D8Bv5_OM.pdf` | sonido-7.com, through the [Internet Archive](https://web.archive.org/web/20140328231712/http://www.sonido-7.com/d8b/files/userguides/D8Bv5_OM.pdf) |
| `original source/hdr_og.pdf` | A Brandfolder download |
| `original source/d8b51_build445_disk*.exe` | Public download, exact source not recorded |

The two zip files hold the same installers plus floppy images made from them. The HDR zip also has a **modified** Disk 1 that offers to erase the recorder's internal drive. This project doesn't use it, and its warning is in the zip's own README.

## Licensing

Different parts of this repository belong to different people:

- **Mackie's software and manuals** remain the copyright of their owners. No license from this project covers them, and nothing here grants you rights to them. They were already publicly available online and are included to help preserve discontinued products. Rights holders can open an issue about any file.
- **Everything else**, meaning the container setup, the changes to QEMU and the documentation, is licensed under the [GNU GPL, version 2](LICENSE) or, at your option, any later version. The QEMU changes modify code under that same license. If you share a built container image, the GPL also requires you to offer the matching source.

The container also includes Debian packages and other software under their own licenses. The [software bill of materials](sbom/README.md) lists them all.

The screenshots show Mackie's software, so its owners' rights apply to what they depict.

## Not affiliated with Mackie

This is an independent project. It is not affiliated with, endorsed by or supported by Mackie or its owners. Mackie, Digital 8•Bus and HDR24/96 are trademarks of their respective owners, used here only to identify the products. Please don't contact Mackie for help with this project.

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
