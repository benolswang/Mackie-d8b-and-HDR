#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the software bill of materials (SPDX 2.3) for this repository and the container it builds.

    python3 sbom/generate.py            describe the container as Docker builds it now
    python3 sbom/generate.py --fresh    first fetch current Debian packages and rebuild everything

Needs Docker, git and Python 3.9 or later. It never starts the Mackie containers or touches their
disks. It writes sbom/mackie-d8b-hdr.<architecture>.spdx.json and sbom/COMPONENTS.md.
"""
import argparse, datetime, hashlib, io, json, pathlib, re, subprocess, sys, tempfile, uuid, zipfile
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/benolswang/Mackie-d8b-and-HDR"
OWNER = "Person: benolswang"
GPL2PLUS = "GPL-2.0-or-later"

# ---- Mackie's files -----------------------------------------------------------------------------
# No scanner recognizes these, so they were examined by hand. Each is pinned by SHA-256: if a file
# changes, the generator stops, and the statements below have to be checked again.
PINNED = {
    "Mackie_HDR2496_OS_1.4_build420.zip": ("hdr-os", "10fc2f98627b92f9e61b8088c351a1e16297cfc548f8e2cc08f2f94b7d51151b"),
    "original source/HDR1_4B420.hqx": ("hdr-os", "e7c64453d0d8b384806bc31862386e082aeb86cb3f6e245e3bec44d2b5812d85"),
    "original source/hdr_og.pdf": ("hdr-manual", "7b40331ba433120d97dd563022a62fce5d0eda03f32eada6dc2a7632c4f5b980"),
    "Mackie_d8b_OS_5.1_build445.zip": ("d8b-os", "00b1a98a9a8d77dbf4fd5b967c3ebdb33574bcaea1e0654ec288e622796d3e6d"),
    "original source/d8b51_build445_disk1.exe": ("d8b-os", "bac4c66b0609b8eac590ea8f6ec21b8d9ed1d2ff717587f7b3322892617fa90f"),
    "original source/d8b51_build445_disk2.exe": ("d8b-os", "d4775c0bba1a25a427c2f1015f58a83b61806fa397fdb4b6044114f926e03643"),
    "original source/d8b51_build445_disk3.exe": ("d8b-os", "192048003e3bd702dc54c8ffcc9c7e40e6658f8d5130d9b7d20354348e87dad9"),
    "original source/D8Bv5_OM.pdf": ("d8b-manual", "5900552f5435bdf792e6806a90d1790bf48a703ca9ca4765963a84073c74d9fe"),
}
MACKIE = "Organization: Mackie Designs Inc."
NOLIC = "LicenseRef-Proprietary-no-license-found"
NOT_COVERED = ("Third-party proprietary work, not covered by this project's GPL license. No license or permission "
               "to redistribute it is claimed or implied.")
MDI = (" Its boot sector code also carries the notice \"Copyright (C) 2000 MDI\"; who MDI refers to hasn't been established.")
MACKIE_PACKAGES = {  # key: name, version, supplier, copyright text, purpose, comment
    "hdr-os": ("Mackie HDR24/96 OS", "1.4 build 420", "(C) 1997, 1999, 2000, 2002 Mackie Designs", "OPERATING-SYSTEM",
               "Install floppies as first downloaded, and a zip of the same floppies. The zip also has a copy of Disk 1 that was "
               "modified for this repository (its format option is turned on); the container doesn't use it." + MDI),
    "d8b-os": ("Mackie Digital 8-Bus (d8b) OS", "5.1 build 445", "Copyright 1998-2001 Mackie Designs, Inc. All rights reserved.",
               "OPERATING-SYSTEM", "Install floppies as first downloaded, and a zip of the same floppies." + MDI),
    "hdr-manual": ("Mackie HDR24/96 owner's manual", "820-225-00 Rev. C1 10/02", "© 2002 Mackie Designs Inc. All rights reserved", "OTHER", "PDF."),
    "d8b-manual": ("Mackie d8b v5.1 owner's manual", "SW0047 Rev. A 5/03", "©2003 Mackie Designs Inc. All Rights Reserved.", "OTHER", "PDF."),
}
FOUND = "Identified from text inside the program, not from a supplier's document: "
INFERRED = "INFERRED, not confirmed: "
EMBEDDED = [  # parents, name, version, supplier, license, copyright, comment
    (("hdr-os", "d8b-os"), "SMX real-time kernel", "3.3", "Organization: Micro Digital Associates, Inc.", NOLIC,
     "Copyright (c) 1988-1998 Micro Digital Associates, Inc. All rights reserved.",
     FOUND + "MackieOS.EXE and the installer both contain \"SMX (R) v3.3 Serial #_____ Copyright (c) 1988-1998 Micro Digital "
     "Associates, Inc.\" That it is the operating system underneath the whole product is inferred."),
    (("hdr-os", "d8b-os"), "Mackie OS Loader (PME.SYS)", "3.0", MACKIE, NOLIC, "Copyright (C) 1997-2000 Mackie Designs.",
     FOUND + "PME.SYS contains \"Mackie OS Loader v3.0\"."),
    (("hdr-os", "d8b-os"), "SciTech Nucleus graphics drivers", None, "Organization: SciTech Software, Inc.", NOLIC,
     "Copyright (C) 1996-1999 SciTech Software; Copyright (C) 1998-1999 SciTech Software, Inc.",
     FOUND + "MackieOS.EXE names \"SciTech Nucleus\" pixel drivers dated May 15 2000, and graphics.bpd carries SciTech's notice. "
     "The product version isn't known."),
    (("hdr-os", "d8b-os"), "zlib", "1.1.2", "NOASSERTION", "Zlib", "NOASSERTION",
     INFERRED + "both installers, and the HDR's MackieOS.EXE, contain the version text \"1.1.2\" beside zlib's error messages, and "
     "the installer data is zlib-compressed. The license is the one zlib is published under; no copy of it was found in the files."),
    (("hdr-os", "d8b-os"), "Helvetica bitmap fonts", "1.0", "NOASSERTION", "NOASSERTION",
     "Copyright (c) 1987 Adobe Systems, Inc., Portions Copyright 1988 Digital Equipment Corp.",
     FOUND + "helv11.fnt, helv13.fnt and helv29.fnt carry this notice. No license text was found with them."),
    (("d8b-os",), "WinImage self-extractor", None, "NOASSERTION", "NOASSERTION", "NOASSERTION",
     INFERRED + "the three d8b .exe downloads are Windows programs that contain the names \"WinImage\" and \"sfx1632s.dll\"."),
    (("d8b-os",), "zlib inflate", "1.1.4", "NOASSERTION", "Zlib", "Copyright 1995-2002 Mark Adler",
     FOUND + "the d8b .exe downloads contain \"inflate 1.1.4 Copyright 1995-2002 Mark Adler\". The license is the one zlib is "
     "published under; no copy of it was found in the files."),
]

# ---- Debian licenses ----------------------------------------------------------------------------
# Copyright files without machine-readable license names, read by hand: source package -> main license.
# The file's whole text is always attached too, because each one lists further licenses.
READ_BY_HAND = {
    "debian-archive-keyring": "GPL-2.0-or-later",
    "gcc-14": "GPL-3.0-or-later WITH GCC-exception-3.1",
    "libxcrypt": "LGPL-2.1-or-later",
    "pixman": "MIT",
    "python3-defaults": "Python-2.0",
    "python3.13": "Python-2.0",
    "qemu": "GPL-2.0-only",
    "seabios": "LGPL-3.0-only AND LGPL-2.0-only",
    "unzip": "Info-ZIP",
}
# Debian short name (lower case) -> SPDX id. A name with a signature is mapped only if Debian's text has it,
# since Debian uses names such as "MIT" for more than one license. Anything else is kept as a LicenseRef.
MIT_TEXT = "The above copyright notice and this permission notice"
SPDX = {
    "expat": ("MIT", MIT_TEXT), "mit": ("MIT", MIT_TEXT), "x11": ("X11", "Except as contained in this notice"),
    "bsd-2-clause": ("BSD-2-Clause", "Redistribution and use"), "bsd-2-clauses": ("BSD-2-Clause", "Redistribution and use"),
    "bsd-3-clause": ("BSD-3-Clause", "endorse or promote"), "bsd-4-clause": ("BSD-4-Clause", "advertising materials"),
    "bsd-4-clause-uc": ("BSD-4-Clause-UC", "advertising materials"),
    "isc": ("ISC", "Permission to use, copy, modify"), "zlib": ("Zlib", "origin of this software"),
    "apache-2.0": ("Apache-2.0", ""), "apache-2": ("Apache-2.0", ""), "mpl-2.0": ("MPL-2.0", ""), "mpl-2": ("MPL-2.0", ""),
    "mpl-1.1": ("MPL-1.1", ""), "cc0-1.0": ("CC0-1.0", ""), "cc0": ("CC0-1.0", ""), "cc-by-3.0": ("CC-BY-3.0", ""),
    "cc-by-4.0": ("CC-BY-4.0", ""), "cc-by-sa-3.0": ("CC-BY-SA-3.0", ""), "ofl-1.1": ("OFL-1.1", ""),
    "artistic-2": ("Artistic-2.0", ""), "bsl-1.0": ("BSL-1.0", ""), "bsl-1": ("BSL-1.0", ""), "0bsd": ("0BSD", ""),
    "fsfap": ("FSFAP", ""), "fsful": ("FSFUL", ""), "fsfullr": ("FSFULLR", ""), "psf-2": ("PSF-2.0", ""),
    "afl-2.0": ("AFL-2.0", ""), "apsl-2.0": ("APSL-2.0", ""), "curl": ("curl", ""),
}


def die(message):
    sys.exit("sbom: " + message)


def spdx_id(name, text):
    m = re.fullmatch(r"(A?L?GPL)-(\d)(?:\.(\d))?(\+|-or-later|-only)?", name)
    if m:
        return f"{m[1]}-{m[2]}.{m[3] or 0}-{'or-later' if m[4] in ('+', '-or-later') else 'only'}"
    m = re.fullmatch(r"GFDL-NIV-(1\.\d)(\+?)", name)
    if m:
        return f"GFDL-{m[1]}-no-invariants-{'or-later' if m[2] else 'only'}"
    known, signature = SPDX.get(name.lower(), (None, ""))
    flat = " ".join(text.split())
    if not known or (flat and signature not in flat):
        return None
    return None if known == "BSD-2-Clause" and "endorse or promote" in flat else known


class Licenses:
    """Collects the text of every license that has no SPDX id."""
    def __init__(self):
        self.refs = {}

    def ref(self, name, text, comment=None):
        base = rid = "LicenseRef-" + re.sub(r"[^A-Za-z0-9.-]+", "-", name.replace("+", "-or-later")).strip("-")
        if rid in self.refs and self.refs[rid]["extractedText"].split() != text.split():
            rid = f"{base}-{hashlib.sha256(' '.join(text.split()).encode()).hexdigest()[:8]}"
        self.refs.setdefault(rid, {"licenseId": rid, "name": name, "extractedText": text, **({"comment": comment} if comment else {})})
        return rid

    def debian(self, source, package, text):
        """SPDX expression for one Debian copyright file."""
        where = f"/usr/share/doc/{package}/copyright"
        paragraphs = []
        if re.match(r"\s*Format:", text, re.I):
            for block in re.split(r"\n[ \t]*\n", text):
                fields, key = {}, None
                for line in block.splitlines():
                    m = re.match(r"([A-Za-z][A-Za-z-]*):(.*)", line)
                    if m:
                        key = m[1].lower(); fields[key] = m[2].strip()
                    elif key and line[:1] in " \t":
                        fields[key] += "\n" + ("" if line.strip() == "." else line[1:])
                paragraphs.append(fields)
        licensed = [p["license"] for p in paragraphs if "license" in p and ("files" in p or "format" in p)]
        if len(licensed) > 1 and "license" in paragraphs[0] and not paragraphs[0]["license"].split("\n")[0].strip():
            licensed = licensed[1:]  # a prose summary for the whole package; the names come after it
        if not licensed or any(not x.split("\n")[0].strip() for x in licensed):
            whole = self.ref(f"Debian-copyright-file-{source}", text, f"The whole of {where}, which has no machine-readable license names.")
            hand = READ_BY_HAND.get(source)
            return f"{hand} AND {whole}" if hand else whole
        texts = {}
        for p in paragraphs:
            if "license" in p and "files" not in p and "format" not in p:
                name, _, body = p["license"].partition("\n")
                texts.setdefault(name.strip().lower(), body.strip("\n"))
        parts = []
        for x in licensed:
            name, _, body = x.partition("\n")
            parts += self.terms(name.strip(), body.strip("\n"), texts, where)
        return self.join("AND", parts)

    @staticmethod
    def join(operator, terms):
        terms = sorted(set(terms))
        return terms[0] if len(terms) == 1 else f" {operator} ".join(f"({t})" if " OR " in t or " AND " in t else t for t in terms)

    def terms(self, name, body, texts, where):
        """The licenses that apply together. Debian's "and" binds tighter than "or", except after a comma."""
        for splitter in (r",\s+and\s+", r"\s+or\s+", r"\s+and\s+"):
            pieces = [p.strip(" ,") for p in re.split(splitter, name, flags=re.I)]
            if len(pieces) > 1:
                found = [self.terms(p, body, texts, where) for p in pieces]
                return [self.join("OR", [self.join("AND", f) for f in found])] if "or" in splitter else [t for f in found for t in f]
        text = texts.get(name.lower()) or body
        return [spdx_id(name, text) or self.ref("Debian-" + name, text or f"See {where} in the Debian package.")]


# ---- what's in the container --------------------------------------------------------------------
IN_IMAGE = r'''
import glob, hashlib, json, os, subprocess
run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
fields = "Package Version Architecture source:Package source:Version Homepage".split()
debs = [dict(zip(fields, l.split("\t"))) for l in run("dpkg-query", "-W", "-f", "\t".join("${%s}" % f for f in fields) + "\n").splitlines()]
for d in debs:
    d["copyright"] = open("/usr/share/doc/%s/copyright" % d["Package"], encoding="utf-8", errors="replace").read()
owner = {}
for f in glob.glob("/var/lib/dpkg/info/*.list"):
    name = os.path.basename(f)[:-5].split(":")[0]
    for p in open(f).read().splitlines():
        owner[os.path.realpath(os.path.dirname(p)) + "/" + os.path.basename(p)] = name
unowned = {}
for top in ("/usr", "/opt", "/srv", "/app", "/home", "/var/www"):
    for folder, dirs, files in os.walk(top):
        for n in files:
            p = os.path.join(folder, n)
            if p not in owner and not os.path.islink(p) and not n.endswith(".pyc"):
                unowned[p] = hashlib.sha256(open(p, "rb").read()).hexdigest()
qemu = "/usr/local/bin/qemu-system-i386"
linked = set()
for l in run("ldd", qemu).splitlines():
    if "=>" in l:
        linked.add(owner[os.path.realpath(l.split()[2])])
print(json.dumps(dict(debs=debs, unowned=unowned, linked=sorted(linked), debian=open("/etc/debian_version").read().strip(),
    qemu_version=run(qemu, "--version").splitlines()[0], pako=open("/usr/share/novnc/vendor/pako/README.md").read())))
'''
IN_BUILD = r'''
import glob, hashlib, json, re, subprocess
run = lambda *a, **k: subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
tar, = glob.glob("/src/qemu_*.orig.tar.xz"); dsc, = glob.glob("/src/qemu_*.dsc")
soft = open("/src/q/fpu/softfloat.c").read()
deps = run("ninja", "-t", "deps", cwd="/src/o")
print(json.dumps(dict(tar=tar.split("/")[-1], tar_sha=sha(tar), dsc=re.search(r"^Version: (.*)$", open(dsc).read(), re.M)[1],
    uris=run("apt-get", "source", "--print-uris", "--download-only", "qemu", cwd="/tmp"), binary=sha("/src/o/qemu-system-i386"),
    softfloat=re.search(r"/\*\n=+\n(.*?)\n=+\n\*/", soft, re.S)[1], license=open("/src/q/LICENSE").read(),
    patches={p: sha("/patch/" + p) for p in ("patch_ati.py", "ati_pm4.inc")},
    built_in=[n for n in ("libvduse", "libvhost-user") if "subprojects/%s/%s.c" % (n, n) in deps],
    keycodemapdb=re.search(r"revision = (\w+)", open("/src/q/subprojects/keycodemapdb.wrap").read())[1])))
'''


def docker(*args, **kw):
    return subprocess.run(["docker", *args], check=True, stdout=subprocess.PIPE, text=True, **kw).stdout


def inspect_container(fresh):
    tags = ["mackie-sbom-build", "mackie-sbom-image"]  # own tags, so a container already in use keeps its image
    try:
        with tempfile.TemporaryDirectory() as t:
            meta = pathlib.Path(t, "meta.json")
            docker("build", "-q", *(["--pull", "--no-cache"] if fresh else []), "-t", tags[0], "--target", "build", str(ROOT / "container"))
            docker("build", "-q", *(["--no-cache-filter", "stage-1"] if fresh else []), "--metadata-file", str(meta), "-t", tags[1], str(ROOT / "container"))
            materials = json.loads(meta.read_text())["buildx.build.provenance"]["materials"]
        python = ("run", "--rm", "-i", "--network", "none", "--entrypoint", "python3")
        image = json.loads(docker(*python, tags[1], "-I", "-", input=IN_IMAGE))
        build = json.loads(docker(*python, tags[0], "-I", "-", input=IN_BUILD))
        image["arch"] = json.loads(docker("image", "inspect", tags[1]))[0]["Architecture"]
    finally:
        subprocess.run(["docker", "image", "rm", *tags], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = [m for m in materials if m["uri"].startswith("pkg:docker/debian@")]
    if len(base) != 1:
        die("couldn't tell which Debian base image was used")
    image["base"] = (re.match(r"pkg:docker/debian@([^?]+)", base[0]["uri"])[1], base[0]["digest"]["sha256"])
    return image, build


# ---- the document -------------------------------------------------------------------------------
class Document:
    def __init__(self):
        self.packages, self.files, self.relationships, self.licenses = [], [], [], Licenses()

    def link(self, a, kind, b, comment=None):
        self.relationships.append({"spdxElementId": a, "relationshipType": kind, "relatedSpdxElement": b, **({"comment": comment} if comment else {})})

    def package(self, key, name, version=None, supplier="NOASSERTION", declared="NOASSERTION", concluded="NOASSERTION",
                copyright="NOASSERTION", download="NOASSERTION", purl=None, cpe=None, sha256=None, files=None, **more):
        sid = "SPDXRef-" + re.sub(r"[^A-Za-z0-9.-]", "-", key.replace("+", "plus"))
        p = {"SPDXID": sid, "name": name, **({"versionInfo": version} if version else {}), "supplier": supplier,
             "downloadLocation": download, "filesAnalyzed": bool(files), "licenseConcluded": concluded, "licenseDeclared": declared,
             "copyrightText": copyright, **{k: v for k, v in more.items() if v}}
        refs = [("PACKAGE-MANAGER", "purl", purl), ("SECURITY", "cpe23Type", cpe)]
        if purl or cpe:
            p["externalRefs"] = [{"referenceCategory": c, "referenceType": t, "referenceLocator": v} for c, t, v in refs if v]
        if sha256:
            p["checksums"] = [{"algorithm": "SHA256", "checksumValue": sha256}]
        if files:
            sha1s = sorted(f["checksums"][0]["checksumValue"] for f in files)
            p["packageVerificationCode"] = {"packageVerificationCodeValue": hashlib.sha1("".join(sha1s).encode()).hexdigest()}
            p["licenseInfoFromFiles"] = sorted({x for f in files for x in f["licenseInfoInFiles"]})
            for f in files:
                self.link(sid, "CONTAINS", f["SPDXID"])
        self.packages.append(p)
        return sid

    def file(self, path, data, license="NOASSERTION", in_file="NOASSERTION", copyright="NOASSERTION", comment=None):
        sums = [{"algorithm": a.upper(), "checksumValue": hashlib.new(a, data).hexdigest()} for a in ("sha1", "sha256")]
        f = {"SPDXID": "SPDXRef-File-" + hashlib.sha256(path.encode()).hexdigest()[:16], "fileName": "./" + path, "checksums": sums,
             "licenseConcluded": license, "licenseInfoInFiles": [in_file], "copyrightText": copyright, **({"comment": comment} if comment else {})}
        self.files.append(f)
        return f


def add_repository(doc, image):
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True).stdout.split("\0")[:-1]
    groups = {"setup": [], "screenshots": [], **{k: [] for k in MACKIE_PACKAGES}}
    members = []
    for path in sorted(tracked):
        if path.startswith("sbom/") or path.startswith(".") or (path.endswith(".md") and "/" not in path):
            continue  # this folder and the repository's own documents
        data = (ROOT / path).read_bytes()
        if path in PINNED:
            key, want = PINNED[path]
            if hashlib.sha256(data).hexdigest() != want:
                die(f"{path} changed. Check the statements about it in sbom/generate.py, then update its SHA-256 there.")
            f = doc.file(path, data, NOLIC, "NONE", comment=NOT_COVERED)
            groups[key].append(f)
            if path.endswith(".zip"):
                members.append((f, path, data))
        elif path.startswith("screenshots/"):
            groups["screenshots"].append(doc.file(path, data, comment="Shows Mackie's software; its owners' rights apply to what is depicted."))
        elif path == "LICENSE":
            groups["setup"].append(doc.file(path, data, comment="The text of the GNU GPL, version 2."))
        elif path.startswith("container/"):
            tag = re.search(rb"SPDX-License-Identifier: ([\w.-]+)", data)
            groups["setup"].append(doc.file(path, data, GPL2PLUS, tag[1].decode() if tag else "NONE"))
        else:
            die(f"{path} is new. Say in add_repository() in sbom/generate.py whose it is and how it's licensed.")
    missing = set(PINNED) - set(tracked)
    if missing:
        die(f"no longer in the repository: {sorted(missing)}. Remove them from sbom/generate.py.")

    repo = doc.package("repository", "Mackie-d8b-and-HDR", supplier=OWNER, download="git+" + REPO + ".git", homepage=REPO, primaryPackagePurpose="SOURCE",
                       comment="The Git repository. Its parts have different owners and licenses, so none is stated for the whole. "
                               "File lists leave out the README and other project documents, which are GPL-2.0-or-later.")
    setup = doc.package("container-setup", "Container setup and QEMU changes", supplier=OWNER, declared=GPL2PLUS, concluded=GPL2PLUS,
                        download="git+" + REPO + ".git#container", files=groups["setup"], primaryPackagePurpose="SOURCE",
                        comment="This project's own work, apart from the QEMU code quoted in patch_ati.py, which is under QEMU's licenses.")
    shots = doc.package("screenshots", "Screenshots", supplier=OWNER, files=groups["screenshots"], primaryPackagePurpose="OTHER",
                        comment="They show Mackie's software, so its owners' rights apply to what they depict.")
    doc.link(repo, "CONTAINS", setup)
    doc.link(repo, "CONTAINS", shots)
    doc.licenses.refs[NOLIC] = {"licenseId": NOLIC, "name": "Proprietary; no license found",
        "extractedText": "No license text was found with this software. It carries its owner's copyright notice.",
        "comment": "Not a license. It marks third-party proprietary work that this project's license doesn't cover, and for which no permission is claimed or implied."}
    ids = {}
    for key, (name, version, copyright, purpose, comment) in MACKIE_PACKAGES.items():
        ids[key] = doc.package("mackie-" + key, name, version, MACKIE, NOLIC, NOLIC, copyright, files=groups[key], primaryPackagePurpose=purpose,
                               licenseComments=NOT_COVERED, comment=comment + " Where each file came from is in the repository's README.")
        doc.link(repo, "CONTAINS", ids[key])
    for parents, name, version, supplier, license, copyright, comment in EMBEDDED:
        sid = doc.package("embedded-" + name + ("-" + version if version else ""), name, version, supplier, license, NOLIC if license == NOLIC else "NOASSERTION",
                          copyright, comment=comment, licenseComments=NOT_COVERED if license == NOLIC else None)
        for p in parents:
            doc.link(ids[p], "CONTAINS", sid)
    for outer, path, data in members:  # the zips' contents, so that the floppy images can be looked up by hash
        z, inner = zipfile.ZipFile(io.BytesIO(data)), {}
        for n in sorted(i.filename for i in z.infolist() if not i.is_dir()):
            ours = n in ("README.txt", "SHA256SUMS.txt")
            inner[n] = doc.file(f"{path}/{n}", z.read(n), "NOASSERTION" if ours else NOLIC, "NONE", comment="Inside the zip. " + (
                "Notes added when the zip was made; not Mackie's." if ours else "Modified copy, not as Mackie released it. " + NOT_COVERED if n.startswith("modified") else NOT_COVERED))
            doc.link(outer["SPDXID"], "CONTAINS", inner[n]["SPDXID"])
        for n in inner:
            if n.startswith("modified"):
                doc.link(inner[n]["SPDXID"], "DESCENDANT_OF", inner["floppy_images/HDR420D1.img"]["SPDXID"])
    return repo, setup, ids, {f["fileName"][2:]: f for f in groups["setup"]}


GENERATED = {
    "/usr/sbin/policy-rc.d",  # five-line script added by the Debian base image, so that services don't start
    "/usr/local/share/ca-certificates/orbstack-root.crt",  # not in the image: OrbStack adds it to running containers
}


def add_container(doc, image, build, setup, own):
    arch, by_hash = image["arch"], {f["checksums"][1]["checksumValue"]: f for f in own.values()}
    qemu_path = "/usr/local/bin/qemu-system-i386"
    # Every program file has to be accounted for: Debian's, this project's, or the QEMU built here.
    unknown = [p for p, h in image["unowned"].items() if p != qemu_path and h not in by_hash and p not in GENERATED]
    if unknown:
        die("the container has files from an unknown source: " + ", ".join(sorted(unknown)))
    if image["unowned"].get(qemu_path) != build["binary"]:
        die("the container's QEMU isn't the one from the build stage")
    if any(own["container/" + n]["checksums"][1]["checksumValue"] != h for n, h in build["patches"].items()):
        die("QEMU was built with different changes from the ones in container/")

    sid = doc.package("container-image", "mackie-legacy", supplier=OWNER, download="git+" + REPO + ".git#container/Dockerfile", primaryPackagePurpose="CONTAINER",
                      comment=f"The linux/{arch} container image that container/compose.yaml builds. It isn't published anywhere: everyone builds their own, from the Debian "
                              "packages current that day, so versions can differ from the ones here. Mackie's software isn't in the image; it's read from the repository on first start.")
    tag, digest = image["base"]
    base = doc.package("base-image", "debian", tag, "Organization: Debian", download="https://hub.docker.com/_/debian", sha256=digest,
                       purl=f"pkg:oci/debian@sha256%3A{digest}?arch={arch}&repository_url=docker.io%2Flibrary%2Fdebian&tag={tag}", primaryPackagePurpose="CONTAINER",
                       comment=f"Base image, Debian {image['debian']}. The checksum is its registry digest. Its packages are listed one by one.")
    doc.link(sid, "DESCENDANT_OF", base)
    doc.link(sid, "GENERATED_FROM", setup, "These of its files are copied in unchanged: " + ", ".join(sorted(p for p, h in image["unowned"].items() if h in by_hash)))

    debs = {}
    distro = "debian-" + image["debian"].split(".")[0]
    for d in sorted(image["debs"], key=lambda d: d["Package"]):
        name, version, src = d["Package"], d["Version"], d["source:Package"]
        debs[name] = doc.package("deb-" + name, name, version, "Organization: Debian", doc.licenses.debian(src, name, d["copyright"]),
            purl=f"pkg:deb/debian/{quote(name, safe='')}@{quote(version, safe='~')}?arch={d['Architecture']}&distro={distro}",
            homepage=d["Homepage"] if re.match(r"https?://\S+$", d["Homepage"]) else None,
            sourceInfo=f"Debian source package {src} {d['source:Version']}",
            licenseComments="Every license named in the package's Debian copyright file, joined with AND. Some may cover only parts that aren't in the binary package."
                            + (" The main license was read by hand." if src in READ_BY_HAND else ""))
        doc.link(sid, "CONTAINS", debs[name])

    pako = re.search(r"pako version (\d[\d.]*\d)", image["pako"])[1]
    doc.link(debs["novnc"], "CONTAINS", doc.package("bundled-pako", "pako", pako, declared="MIT AND Zlib", purl=f"pkg:npm/pako@{pako}",
             comment="JavaScript zlib bundled inside noVNC. noVNC converted it and removed unused parts."))

    version = re.search(r"version (\S+)", image["qemu_version"])[1]
    url = re.search(r"'(\S+\.orig\.tar\.xz)'", build["uris"])[1].replace("http://", "https://")
    source = doc.package("qemu-source", "QEMU source", build["dsc"], "Organization: Debian", "GPL-2.0-only", download=url, sha256=build["tar_sha"],
        packageFileName=build["tar"], homepage="https://www.qemu.org", purl=f"pkg:deb/debian/qemu@{quote(build['dsc'], safe='~')}?arch=source&distro={distro}",
        primaryPackagePurpose="SOURCE", licenseComments=build["license"].strip(),
        comment="Debian's copy of the QEMU release, with some bundled firmware removed. Used only while building; not in the image.")
    qemu = doc.package("qemu-system-i386", "QEMU (qemu-system-i386, modified)", version, OWNER, "GPL-2.0-only", "GPL-2.0-only", sha256=build["binary"],
        download="git+" + REPO + ".git#container/Dockerfile", homepage="https://www.qemu.org", primaryPackagePurpose="APPLICATION", originator="Organization: The QEMU Project",
        cpe=f"cpe:2.3:a:qemu:qemu:{version}:*:*:*:*:*:*:*", purl=f"pkg:generic/qemu@{version}?download_url={quote(url, safe='')}&checksum=sha256:{build['tar_sha']}",
        sourceInfo=f"Compiled in container/Dockerfile from {build['tar']} after container/patch_ati.py changed it. Debian's own patches ({build['dsc']}) aren't applied.",
        licenseComments="QEMU as a whole is GPL version 2; parts are under compatible licenses (see QEMU source). This project's changes are GPL-2.0-or-later.",
        comment=f"The emulator, at {qemu_path}. Not a Debian package, so scanners that read package lists miss it. The checksum is of the {arch} program file; a rebuild may differ.")
    doc.link(sid, "CONTAINS", qemu)
    doc.link(qemu, "GENERATED_FROM", source)
    for n in build["patches"]:
        doc.link(own["container/" + n]["SPDXID"], "PATCH_FOR", source)
    for lib in image["linked"]:
        doc.link(qemu, "DYNAMIC_LINK", debs[lib])
    soft = doc.licenses.ref("SoftFloat-2a", build["softfloat"])
    parts = [("Berkeley SoftFloat (as modified in QEMU)", "2a", f"{soft} AND BSD-3-Clause AND GPL-2.0-or-later", "Floating-point code in QEMU's fpu/softfloat.c."),
             ("keycodemapdb", build["keycodemapdb"], "GPL-2.0-or-later OR BSD-3-Clause", "Key code tables generated from it are compiled in.")]
    parts += [(n, None, "GPL-2.0-or-later", "From QEMU's subprojects folder; same version as QEMU.") for n in build["built_in"]]
    for name, v, license, comment in parts:
        doc.link(qemu, "CONTAINS", doc.package("qemu-part-" + name.split(" (")[0], name, v, declared=license, comment="Compiled into the emulator. " + comment))
    return sid


def components(doc, spdx_name, arch, debian):
    """The same list for people."""
    packages = {p["SPDXID"]: p for p in doc["packages"]}
    def show(x):
        x = {"NOASSERTION": "Not stated", NOLIC: "Proprietary, no license found"}.get(x, x)
        x = "See its copyright file" if re.fullmatch(r"LicenseRef-Debian-copyright-file-\S+", x) else x
        x = re.sub(r"LicenseRef-Debian-copyright-file-\S+", "others in its copyright file", x)
        return re.sub(r"LicenseRef-(?:Debian-)?([^\s()]+?)(?:-[0-9a-f]{8})?(?=[\s()]|$)", r"\1", x)
    cell = lambda x: x.replace("|", "\\|").replace("\n", " ")
    row = lambda p, *extra: "| " + " | ".join(map(cell, [p["name"], p.get("versionInfo", ""), show(p["licenseDeclared"]), *extra])) + " |"
    pick = lambda *starts: [p for i, p in packages.items() if i.startswith(tuple("SPDXRef-" + s for s in starts))]
    table = lambda head, rows: "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *rows])
    noted = ["Name", "Version", "License", "Notes"]
    debs = pick("deb-")
    return f"""<!-- Written by sbom/generate.py. Don't edit by hand. -->
# Components

The same list as [{spdx_name}]({spdx_name}), for reading. It describes the **linux/{arch}** container, based on Debian {debian}. [README.md](README.md) explains what it covers.

## This project's own work

{table(noted, [row(p, p["comment"]) for p in pick("container-setup", "screenshots")])}

## Mackie's software and manuals

{NOT_COVERED}

{table(noted, [row(p, p["comment"]) for p in pick("mackie-")])}

### Found inside Mackie's software

{table(noted, [row(p, p["comment"]) for p in pick("embedded-")])}

## The emulator, built from source

{table(noted, [row(p, " ".join(x for x in (p.get("sourceInfo"), p["comment"]) if x)) for p in pick("qemu-")])}

## Debian packages in the container ({len(debs)})

The license column joins every license named in the package's Debian copyright file, so it can include licenses of parts that aren't installed. Names that aren't standard SPDX names are Debian's; their full texts are in the SPDX file.

{table(["Name", "Version", "Licenses"], [row(p) for p in debs])}

### Bundled inside a Debian package

{table(noted, [row(p, p["comment"]) for p in pick("bundled-")])}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fresh", action="store_true", help="rebuild the container with current Debian packages first (several minutes)")
    image, build = inspect_container(parser.parse_args().fresh)
    doc = Document()
    repo, setup, mackie, own = add_repository(doc, image)
    container = add_container(doc, image, build, setup, own)
    for key in ("hdr-os", "d8b-os"):
        doc.link(mackie[key], "RUNTIME_DEPENDENCY_OF", container, "Read from the repository on first start; not in the image.")
    body = {"packages": doc.packages, "files": doc.files, "relationships": [
                {"spdxElementId": "SPDXRef-DOCUMENT", "relationshipType": "DESCRIBES", "relatedSpdxElement": x} for x in (repo, container)] + doc.relationships,
            "hasExtractedLicensingInfos": [doc.licenses.refs[k] for k in sorted(doc.licenses.refs)]}
    out = ROOT / "sbom" / f"mackie-d8b-hdr.{image['arch']}.spdx.json"
    created = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if out.exists():  # nothing changed: keep the date, so the file stays identical
        old = json.loads(out.read_text(encoding="utf-8"))
        if all(old.get(k) == v for k, v in body.items()):
            created = old["creationInfo"]["created"]
    unique = uuid.uuid5(uuid.NAMESPACE_URL, REPO + created + json.dumps(body, sort_keys=True))
    head = {"spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT", "name": f"Mackie-d8b-and-HDR ({image['arch']})",
            "documentNamespace": f"{REPO}/sbom/{image['arch']}/{unique}",
            "creationInfo": {"created": created, "creators": [OWNER, "Tool: sbom/generate.py"]},
            "comment": f"Describes the repository and the linux/{image['arch']} container built from it. Statements marked INFERRED are unconfirmed. This project isn't affiliated with Mackie."}
    out.write_text(json.dumps({**head, **body}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "sbom" / "COMPONENTS.md").write_text(components(body, out.name, image["arch"], image["debian"]), encoding="utf-8")
    print(f"{out.relative_to(ROOT)}: {len(doc.packages)} packages, {len(doc.files)} files")


if __name__ == "__main__":
    main()
