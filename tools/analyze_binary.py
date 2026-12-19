#!/usr/bin/env python3
"""
analyze_binary.py - reproducible static analysis for the sample reports.

Downloads a real, safe, open-source Windows binary (PuTTY plink, MIT licence),
computes real integrity hashes, extracts real PE structure, entropy, imports,
version metadata and strings, and writes the result to JSON.

Usage:  python analyze_binary.py
Output: plink-analysis.json (next to this script)
"""
import datetime
import hashlib
import json
import math
import os
import re
import sys
import urllib.request

import pefile

URL = "https://the.earth.li/~sgtatham/putty/latest/w64/plink.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "plink.exe")
OUT = os.path.join(HERE, "plink-analysis.json")


def entropy(blob):
    if not blob:
        return 0.0
    counts = [0] * 256
    for b in blob:
        counts[b] += 1
    n = len(blob)
    e = 0.0
    for c in counts:
        if c:
            p = c / n
            e -= p * math.log2(p)
    return e


def download():
    if os.path.exists(CACHE) and os.path.getsize(CACHE) > 20000:
        return
    print("Downloading", URL)
    urllib.request.urlretrieve(URL, CACHE)


def extract_strings(blob, minlen=5):
    pat = re.compile(rb"[\x20-\x7e]{%d,}" % minlen)
    return [m.group().decode("ascii", "replace") for m in pat.finditer(blob)]


def main():
    download()
    raw = open(CACHE, "rb").read()
    data = {"file": os.path.basename(CACHE), "size_bytes": len(raw)}
    data["sha256"] = hashlib.sha256(raw).hexdigest()
    data["md5"] = hashlib.md5(raw).hexdigest()
    data["sha1"] = hashlib.sha1(raw).hexdigest()

    pe = pefile.PE(CACHE, fast_load=False)
    fh, oh = pe.FILE_HEADER, pe.OPTIONAL_HEADER

    machine_map = {0x14C: "x86 (32-bit)", 0x8664: "x86-64 (64-bit)", 0x1C0: "ARM", 0xAA64: "ARM64"}
    data["machine"] = machine_map.get(fh.Machine, hex(fh.Machine))
    data["machine_raw"] = hex(fh.Machine)
    data["pe_magic"] = "PE32+" if oh.Magic == 0x20B else "PE32"
    data["timestamp"] = datetime.datetime.fromtimestamp(
        fh.TimeDateStamp, datetime.timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["subsystem"] = {2: "Windows GUI", 3: "Windows Console"}.get(oh.Subsystem, str(oh.Subsystem))
    data["image_base"] = hex(oh.ImageBase)
    data["entry_point"] = hex(oh.AddressOfEntryPoint)
    data["num_sections"] = fh.NumberOfSections

    sections = []
    for s in pe.sections:
        name = s.Name.rstrip(b"\x00").decode("latin1", "replace")
        ent = entropy(s.get_data())
        sections.append({
            "name": name,
            "vaddr": hex(oh.ImageBase + s.VirtualAddress),
            "vsize": int(s.Misc_VirtualSize),
            "rawsize": int(s.SizeOfRawData),
            "entropy": round(ent, 4),
            "packed_indicator": ent > 7.2,
        })
    data["sections"] = sections
    data["max_section_entropy"] = round(max((s["entropy"] for s in sections), default=0), 4)
    data["likely_packed"] = data["max_section_entropy"] > 7.2

    imports = []
    if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
        for entry in pe.DIRECTORY_ENTRY_IMPORT:
            dll = entry.dll.decode("latin1", "replace")
            funcs = []
            for imp in entry.imports:
                if imp.name:
                    funcs.append(imp.name.decode("latin1", "replace"))
                elif imp.ordinal is not None:
                    funcs.append("#%d" % imp.ordinal)
            imports.append({"dll": dll, "count": len(funcs), "functions": funcs})
    data["imports"] = imports
    data["import_dll_count"] = len(imports)
    data["import_func_total"] = sum(i["count"] for i in imports)

    exports = []
    if hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
        for e in pe.DIRECTORY_ENTRY_EXPORT.symbols[:50]:
            exports.append(e.name.decode("latin1", "replace") if e.name else "#%s" % e.ordinal)
    data["exports"] = exports

    vi = {}
    try:
        if hasattr(pe, "FileInfo"):
            for ftype in pe.FileInfo:
                for entry in ftype:
                    if hasattr(entry, "StringTable"):
                        for st in entry.StringTable:
                            for k, v in st.entries.items():
                                vi[k.decode("latin1", "replace")] = v.decode("latin1", "replace")
    except Exception as ex:
        vi["_error"] = str(ex)
    def clean_text(s):
        s = s.replace("\u00c2\u00a9", "").replace("\u00a9", "")
        return " ".join(s.split())
    vi = {k: clean_text(v) for k, v in vi.items()}
    data["version_info"] = vi

    strs = extract_strings(raw, 5)
    uniq, seen = [], set()
    for s in strs:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    data["strings_total"] = len(strs)
    data["strings_unique"] = len(uniq)

    data["strings_sample_urls"] = [s for s in uniq if "://" in s][:12]
    data["strings_sample_dlls"] = sorted({s for s in uniq if s.lower().endswith(".dll")})[:15]
    data["strings_sample_paths"] = [
        s for s in uniq if ("\\" in s and len(s) < 90) or (s.startswith("/") and len(s) < 60)
    ][:12]
    data["strings_longest"] = sorted(uniq, key=len, reverse=True)[:8]
    data["strings_sample_general"] = [s for s in uniq if 12 <= len(s) <= 60][:25]

    def human_readable(s):
        """Reject byte fragments and random-looking strings from marker samples."""
        if len(s) < 8:
            return False
        if any(ord(c) < 32 or ord(c) > 126 for c in s):
            return False
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,:;-_/\\()[]{}'\"=+<>&|!?@#%^*~")
        ratio = sum(1 for c in s if c in allowed) / len(s)
        if ratio < 0.9:
            return False
        known = any(tok in s for tok in ("SSH", "OpenSSH", "Telnet", "Rlogin", "KEX", "AES", "HMAC", "zlib", "ssh-"))
        return (" " in s) or known

    markers = {}
    for probe in ["PuTTY", "MIT", "simon", "tatham", "plink", "SSH", "OpenSSH", "zlib", "Copyright"]:
        markers[probe] = [s for s in uniq if probe.lower() in s.lower() and human_readable(s)][:4]
    data["markers"] = markers

    data["debug_dirs"] = len(pe.DIRECTORY_ENTRY_DEBUG) if hasattr(pe, "DIRECTORY_ENTRY_DEBUG") else 0
    data["is_dotnet"] = hasattr(pe, "DIRECTORY_ENTRY_COM_DESCRIPTOR")

    json.dump(data, open(OUT, "w", encoding="utf-8"), indent=2)
    print("Wrote", OUT)
    print("SHA-256:", data["sha256"])
    print("Size:", data["size_bytes"], "bytes")
    print("Format:", data["machine"], data["pe_magic"], data["subsystem"])
    print("Max entropy:", data["max_section_entropy"], "packed:", data["likely_packed"])
    print("Imports:", data["import_dll_count"], "DLLs /", data["import_func_total"], "functions")
    print("Strings:", data["strings_total"], "total /", data["strings_unique"], "unique")


if __name__ == "__main__":
    main()
