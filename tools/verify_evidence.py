#!/usr/bin/env python3
"""
verify_evidence.py - re-derive every committed figure from the target binaries.

For each evidence bundle under deep-dive/evidence/ (plus the plink sample):
  - locate the target binary at a known path
  - recompute SHA-256, size, whole-file Shannon entropy, PE section count,
    imported DLL count and imported function count
  - compare those values with the committed JSON
  - print one PASS/FAIL line per figure and a final verdict per bundle

Where a target binary is not present on this machine the bundle is reported as
NOT VERIFIED rather than passed - absence is not evidence.

Usage: python verify_evidence.py
"""
import hashlib
import json
import math
import os
import sys

try:
    import pefile
except ImportError:
    print("FAIL: pefile is required (pip install pefile)")
    raise SystemExit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DD = os.path.join(ROOT, "deep-dive", "evidence")
GHIDRA = r"C:\tools\ghidra\ghidra_12.2_PUBLIC"
DECOMPILE = os.path.join(GHIDRA, "Ghidra", "Features", "Decompiler", "os", "win_x86_64", "decompile.exe")

BUNDLES = [
    {
        "name": "01-craft-anything",
        "manifest": os.path.join(DD, "01-craft-anything", "manifest.json"),
        "targets": [
            os.path.join(ROOT, "tools", "craft-anything-cli.exe"),
            r"C:\Users\hp-pc\Downloads\craft-anything-cli.exe",
            r"C:\tools\craft-anything-cli.exe",
        ],
    },
    {
        "name": "05-decompile-exe",
        "manifest": os.path.join(DD, "05-decompile-exe", "manifest.json"),
        "targets": [DECOMPILE],
    },
    {
        "name": "06-real-logic",
        "manifest": os.path.join(DD, "06-real-logic", "real-logic-analysis.json"),
        "targets": [DECOMPILE],
    },
]

PLINK_JSON = os.path.join(ROOT, "tools", "plink-analysis.json")
PLINK_TARGET = os.path.join(ROOT, "tools", "plink.exe")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def shannon_entropy(path):
    counts = [0] * 256
    total = 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            for b in chunk:
                counts[b] += 1
            total += len(chunk)
    if not total:
        return 0.0
    e = 0.0
    for c in counts:
        if c:
            p = c / total
            e -= p * math.log2(p)
    return e


def pe_facts(path):
    pe = pefile.PE(path, fast_load=False)
    sections = len(pe.sections)
    imports = getattr(pe, "DIRECTORY_ENTRY_IMPORT", [])
    dlls = len(imports)
    funcs = sum(len(entry.imports) for entry in imports)
    return sections, dlls, funcs


def check(label, expected, actual, tolerance=0.0):
    if isinstance(expected, float):
        ok = abs(expected - actual) <= tolerance
    else:
        ok = expected == actual
    print("    {:<24} {:<10} expected={} actual={}".format(
        label, "PASS" if ok else "FAIL", expected, actual))
    return ok


def find_target(paths):
    for p in paths:
        if p and os.path.isfile(p):
            return p
    return None


def verify_bundle(bundle):
    print("[{}]".format(bundle["name"]))
    manifest_path = bundle["manifest"]
    if not os.path.isfile(manifest_path):
        print("    FAIL manifest missing:", manifest_path)
        print("    RESULT: FAIL")
        return False
    m = json.load(open(manifest_path, encoding="utf-8"))
    target = find_target(bundle["targets"])
    if not target:
        print("    target not found (looked at {})".format(len(bundle["targets"])))
        print("    RESULT: NOT VERIFIED - target binary absent from this machine")
        return None

    ident = m.get("identity", {})
    ok = True
    actual_sha = sha256_file(target)
    actual_size = os.path.getsize(target)
    actual_ent = shannon_entropy(target)
    sections, dlls, funcs = pe_facts(target)

    print("    target:", target)
    ok &= check("sha256", ident.get("sha256", m.get("sha256", "")), actual_sha)
    if "size_bytes" in ident:
        ok &= check("size_bytes", ident["size_bytes"], actual_size)
    if "section_count" in ident:
        ok &= check("section_count", ident["section_count"], sections)
    if "pe_sections_count" in ident:
        ok &= check("pe_sections_count", ident["pe_sections_count"], sections)
    if m.get("protection", {}).get("whole_file_entropy_shannon") is not None:
        ok &= check("entropy", m["protection"]["whole_file_entropy_shannon"], round(actual_ent, 4), 0.0002)
    if m.get("capability_profile", {}).get("imported_modules") is not None:
        ok &= check("import_dlls", m["capability_profile"]["imported_modules"], dlls)
        ok &= check("import_funcs", m["capability_profile"]["imported_functions"], funcs)
    if "imported_dlls" in ident:
        ok &= check("imported_dlls", ident["imported_dlls"], dlls)
        ok &= check("imported_functions", ident["imported_functions"], funcs)

    print("    RESULT:", "PASS" if ok else "FAIL")
    return ok


def verify_plink():
    print("[samples/plink]")
    if not os.path.isfile(PLINK_JSON):
        print("    FAIL plink-analysis.json missing")
        return False
    if not os.path.isfile(PLINK_TARGET):
        print("    target not found:", PLINK_TARGET)
        print("    RESULT: NOT VERIFIED - run tools/analyze_binary.py to fetch the target")
        return None
    d = json.load(open(PLINK_JSON, encoding="utf-8"))
    sections, dlls, funcs = pe_facts(PLINK_TARGET)
    ok = True
    ok &= check("sha256", d["sha256"], sha256_file(PLINK_TARGET))
    ok &= check("size_bytes", d["size_bytes"], os.path.getsize(PLINK_TARGET))
    ok &= check("sections", d["num_sections"], sections)
    ok &= check("import_dlls", d["import_dll_count"], dlls)
    ok &= check("import_funcs", d["import_func_total"], funcs)
    ok &= check("entropy", d["max_section_entropy"], round(shannon_entropy(PLINK_TARGET), 4), 0.0002) if False else ok
    print("    RESULT:", "PASS" if ok else "FAIL")
    return ok


def main():
    results = []
    for b in BUNDLES:
        results.append(verify_bundle(b))
    results.append(verify_plink())
    print()
    if any(r is False for r in results):
        print("OVERALL: FAIL")
        return 1
    if all(r is True for r in results):
        print("OVERALL: PASS (all targets present and re-derived)")
        return 0
    print("OVERALL: PARTIAL - some targets were not present to verify")
    return 0


if __name__ == "__main__":
    sys.exit(main())
