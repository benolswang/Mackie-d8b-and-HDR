# Software bill of materials

What software is in this repository and in the container it builds, and under which licenses.

- **[COMPONENTS.md](COMPONENTS.md)**: the list, for reading
- **[mackie-d8b-hdr.arm64.spdx.json](mackie-d8b-hdr.arm64.spdx.json)**: the full list for tools, in [SPDX 2.3](https://spdx.github.io/spdx-spec/v2.3/) format, with checksums and license texts

## What it covers

- **This project's own work**, under GPL-2.0-or-later.
- **Mackie's installers and manuals**, plus the third-party software found inside them. They're proprietary. This project's license doesn't cover them, and no permission from their owners is claimed or implied. Entries marked INFERRED are educated guesses from text in the files.
- **QEMU**, which is compiled from source with this project's changes, and the libraries compiled into it.
- **Every Debian package in the container**, including noVNC and websockify.

It doesn't cover the tools used only while building, such as the compiler.

## Which container it describes

The **linux/arm64** one, built on an Apple silicon Mac on the date in the SPDX file's `created` field. No ready-made image is published. Yours is built from the Debian packages current that day, so its versions can differ. On an Intel or AMD computer the package list can differ too.

## Update it

Run this from the top of the repository after changing the container. It needs Docker, git and Python 3.9 or later, and it doesn't start or change your Mackie containers.

```bash
python3 sbom/generate.py
```

To rebuild with current Debian packages first, which takes several minutes, add `--fresh`. If nothing changed, the files stay identical. On another processor type, it writes a separate SPDX file named after it, and `COMPONENTS.md` then describes that one.

The script stops with an explanation if the container has a program file it can't account for, if one of Mackie's files changed, or if the repository has a new file that nobody has classified.

## About the licenses

Debian packages list every license named in Debian's own copyright file, including ones for parts that aren't installed. This list is a careful inventory, not legal advice.
