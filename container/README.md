# Mackie HDR 1.4 and d8b 5.1 in a container

Runs Mackie's original, unmodified software and its original operating system in an
emulated PC. You use both from a web browser.

## Start

From this folder, on a computer with Docker or OrbStack:

```bash
TZ=$(readlink /etc/localtime | sed 's#.*zoneinfo/##') docker compose up -d
```

The first start on a new computer builds the emulator (several minutes) and then creates
each product's disk from the two original zip files in the folder above, or from your own
floppy images (see the [main README](../README.md)). Give the software
up to a minute to appear after that.

- HDR: http://localhost:6081/vnc.html?autoconnect=1&resize=scale
- d8b: http://localhost:6082/vnc.html?autoconnect=1&resize=scale

Both addresses work only on this computer. To start just one, add `hdr` or `d8b` to the end
of the start command.

## Stop

```bash
docker compose stop
```

Each running product keeps about one processor core busy, because the original operating
system never idles. Stop them when you're not using them.

## What to expect

- There is no audio, DSP or fader hardware, so neither product plays, records or meters.
- HDR reports "PCI-Audio hardware not Detected!" at start. Click Continue.
- d8b asks for an authorization code. Cancel opens Mackie's own demo mode, which lasts
  7 minutes. To start it again: `docker compose restart d8b`.

## Where things are kept

Each product's virtual hard disk is in a Docker volume (`mackie_hdr`, `mackie_d8b`), so
saved work survives a restart. `docker compose down -v` erases those disks, and the next
start builds new ones. The zip files are only ever read.

## How it works

| File | Purpose |
|---|---|
| `mkdisk.sh`, `unpack.py`, `fat12.py` | Unpack the installers and build a bootable disk. Sets the software's own `serial:off` option, so it doesn't wait for the control hardware. |
| `mkrom.py` | Small boot ROM that turns on disk transfers, which the original BIOS did. |
| `patch_ati.py`, `ati_pm4.inc` | Changes to the QEMU emulator: more of the ATI Rage 128 graphics card, a steady 400 MHz processor clock, realistic mouse timing, and a pointer that follows the browser's. |
| `start.sh` | Starts the emulator and the browser viewer. |
