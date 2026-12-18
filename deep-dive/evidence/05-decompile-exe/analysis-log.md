# Analysis log - decompile.exe (Ghidra 12.2)

| Field | Value |
|---|---|
| Report | Annotated Static Analysis Demonstration - Three MSVC Initializer Functions (Sample) |
| Engagement type | Demonstration of evidence-linked static analysis |
| Analyst | Alexander Sterling |
| First analysis | 2026-11-29 |
| Revised | 2026-12-01 (after evidence-integrity audit) |
| Target | Ghidra decompile.exe (Apache License 2.0, source public) |
| SHA-256 | fddb1ad04e88917b7282e887054d30016bc3659894ec5006258c65eca09c6799 |
| Disclaimer | Self-directed demonstration. No client data. Target is open-source / analyst-owned. |

## Tools used

- Engine: Ghidra 12.2 (REA provider).
- Analyzers: default analyzers.
- Loader: PE loader auto-detected from headers.

## Target facts recorded

| Property | Value |
|---|---|
| Format / arch | PE32+ / x86-64 (machine 0x8664) |
| Compile timestamp | 2026-10-16T12:30:53Z (PE header field) |
| Image base | 0x140000000 |
| PE sections | 5 (.text .rdata .data .pdata .reloc) |
| Ghidra segments | 7 - Headers (1,024 B) + the 5 sections + tdb overlay (6,224 B at 0xff00000000) |
| Imported DLLs / functions | 1 / 89 |
| Procedures (Ghidra) | 6,477 |
| Strings (Ghidra) | 2,773 |

## Timings

| Stage | Time |
|---|---|
| Cold import | ~307 s (prior session, approximate) |
| Warm overview | 1,372 ms |
| Warm per-function decompile | 8.0-8.8 s after the first call (115.8 s) |

## Functions analysed

| Function | Address | Target global | Immediate | Length field | Capacity field |
|---|---|---|---|---|---|
| FUN_140001000 | 0x140001000 | DAT_1402640a8 | 0x61 ('a') | 1 | 0xf |
| FUN_1400010c0 | 0x1400010c0 | DAT_140263fe0 | 0x62 ('b') | 1 | 0xf |
| FUN_140001180 | 0x140001180 | DAT_140263fb8 | 0x6874676e656c ('length') | 6 | 0xf |

## Audit revision (2026-12-01)

An earlier version labelled the 7 Ghidra segments as Sections. The PE file has 5 sections; Ghidra adds a Headers segment and a tdb overlay. The counts are now stated separately. The 6,477 / 2,773 figures were re-verified against a live Ghidra 12.2 session bound to the hash above.

## Provenance rules enforced

1. Every statement names the function and address it came from.
2. Findings from different functions are never merged into one object description.
3. The MSVC layout reading is labelled INFERRED - the binary is stripped, so no symbols confirm the struct.
4. Any figure that cannot be reproduced from the raw files is deleted, not restated.

## Limitations

- Decompiled output is pseudocode, not the author's original source. Variable names are synthetic unless symbols survived (they did not).
- The canary slot, _invoke_watson and atexit paths are compiler-generated toolchain artifacts, not business logic.
- Recovery is static only - the binary was not executed.
- Behaviour of dynamically generated or unpacked-at-runtime code is outside scope.
- Structure-layout readings are INFERRED from toolchain knowledge, not from symbols.
