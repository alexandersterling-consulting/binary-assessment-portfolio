#!/usr/bin/env python3
"""
independent_repro_plink.py - independent reproduction of the plink figures.

This script shares no code with tools/analyze_binary.py:
  - it does not import pefile
  - it parses the PE headers, section table and import directory directly with struct
  - it computes SHA-256, size, per-section entropy, string counts and import counts
    from the raw bytes
  - it compares every value against tools/plink-analysis.json and prints PASS/FAIL

Usage: python independent_repro_plink.py
"""
import hashlib
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(ROOT, "tools", "plink.exe")
JSON_PATH = os.path.join(ROOT, "tools", "plink-analysis.json")

data = open(TARGET, "rb").read()
ref = json.load(open(JSON_PATH, encoding="utf-8"))

# ---- PE headers, parsed by hand ----
e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
assert data[e_lfanew:e_lfanew + 4] == b"PE\0\0", "not a PE file"
coff = e_lfanew + 4
machine, num_sections, timestamp, _, _, opt_size, _ = struct.unpack_from("<HHIIIHH", data, coff)
opt_off = coff + 20
magic = struct.unpack_from("<H", data, opt_off)[0]
dd_off = opt_off + (112 if magic == 0x20B else 96)
import_rva, import_size = struct.unpack_from("<II", data, dd_off + 8)

sec_off = opt_off + opt_size
sections = []
for i in range(num_sections):
    base = sec_off + i * 40
    name = data[base:base + 8].rstrip(b"\x00").decode("latin1")
    vsize, vaddr, rawsize, rawptr = struct.unpack_from("<IIII", data, base + 8)
    sections.append({"name": name, "vsize": vsize, "vaddr": vaddr, "rawsize": rawsize, "rawptr": rawptr})


def rva_to_off(rva):
    for s in sections:
        if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rawsize"]):
            return rva - s["vaddr"] + s["rawptr"]
    return None


def cstr(off):
    end = data.index(b"\x00", off)
    return data[off:end].decode("latin1", "replace")


# ---- import directory walk ----
imports = []
off = rva_to_off(import_rva)
while off is not None:
    ilt, ts, fc, name_rva, iat = struct.unpack_from("<IIIII", data, off)
    if ilt == 0 and name_rva == 0:
        break
    dll = cstr(rva_to_off(name_rva))
    thunk_rva = ilt if ilt else iat
    t_off = rva_to_off(thunk_rva)
    count = 0
    while True:
        val = struct.unpack_from("<Q", data, t_off + count * 8)[0]
        if val == 0:
            break
        count += 1
    imports.append((dll, count))
    off += 20


# ---- entropy ----
def entropy(blob):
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


sec_entropies = []
for s in sections:
    blob = data[s["rawptr"]:s["rawptr"] + s["rawsize"]]
    sec_entropies.append(round(entropy(blob), 4))
max_ent = max(sec_entropies)

# ---- strings ----
strs = [m.group().decode("ascii", "replace") for m in re.finditer(rb"[\x20-\x7e]{5,}", data)]
uniq = len(set(strs))

# ---- checks ----
checks = [
    ("sha256", ref["sha256"], hashlib.sha256(data).hexdigest()),
    ("size_bytes", ref["size_bytes"], len(data)),
    ("num_sections", ref["num_sections"], num_sections),
    ("import_dll_count", ref["import_dll_count"], len(imports)),
    ("import_func_total", ref["import_func_total"], sum(c for _, c in imports)),
    ("strings_total", ref["strings_total"], len(strs)),
    ("strings_unique", ref["strings_unique"], uniq),
    ("max_section_entropy", ref["max_section_entropy"], max_ent),
]

ok = True
for label, expected, actual in checks:
    good = expected == actual
    ok &= good
    print("  {:<20} {:<5} expected={} actual={}".format(label, "PASS" if good else "FAIL", expected, actual))

print("  import table:", ", ".join("{}({})".format(d, c) for d, c in imports))
print("  section entropy:", ", ".join("{:.4f}".format(e) for e in sec_entropies))
print("RESULT:", "ZERO DIFF" if ok else "DIFF FOUND")
sys.exit(0 if ok else 1)
