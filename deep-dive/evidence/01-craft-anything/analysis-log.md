# Analysis log - craft-anything-cli.exe

| Field | Value |
|---|---|
| Report | Annotated Static Analysis Demonstration - Reconnaissance Brief (Sample) |
| Report type | Demonstration of a Binary Triage & Feasibility Brief |
| Analyst | Alexander Sterling |
| First analysis | 2026-11-29 |
| Revised | 2026-12-01 (after evidence-integrity audit) |
| Target | craft-anything-cli.exe |
| SHA-256 | 21e01ccd80e3cc3024101dd1f9df56180cdf269868f6024373763845a1b2e086 |
| Size | 39,992,704 bytes (38.14 MiB) |
| Disclaimer | Self-directed demonstration. No client data. Target is open-source / analyst-owned. |

## Tools used

- Static PE parsing: independent Python header, import and entropy parser.
- REA static analysis, Ghidra 12.2 provider, on the analyst's machine.
- Ghidra headless import was recorded in the original working notes; see revision note below.

## Method applied

1. File identity and SHA-256 hashing - chain-of-custody reference for every finding.
2. PE header parse: machine, compile timestamp, image base, 7-section table.
3. Whole-file Shannon entropy measurement: 6.3819 (below the ~7.2 packed/encrypted heuristic).
4. Import directory parse: 16 imported modules, 235 imported functions.
5. Import grouping by capability (networking, TLS/crypto, GUI, process/memory, shell, version).
6. Export-directory check: no exports declared.
7. Feasibility assessment for scoped understanding.

## Results at a glance

| Measurement | Value |
|---|---|
| Format | PE32+ (64-bit), AMD64 / x86-64, machine 0x8664 |
| Compile timestamp | 2026-11-12T01:30:52Z |
| Image base | 0x140000000 |
| Sections | 7 (.text .rdata .data .pdata .fptable .rsrc .reloc) |
| Whole-file entropy | 6.3819 |
| Imported modules | 16 |
| Imported functions | 235 |
| Packing | none in outer layer (entropy below threshold; complete import table; no packer signatures) |
| Export surface | none |
| Symbols | stripped |

## Audit revision (2026-12-01)

The report was revised after an evidence-integrity audit. The revised version separates what was observed from what was inferred and binds every finding to the SHA-256 above.

## Scope and limitations

- Static analysis only; the binary was never executed.
- No symbol table was present; no function-level decompilation was performed for this brief.
- Import presence indicates linkage, not that a code path is reachable at runtime.
- Findings describe the outer layer only; dynamically loaded or generated code is not covered.
- A compiled binary does not contain its original source code. Decompilers produce pseudocode; any reconstruction is new work based on observed behaviour.

## Provenance

- Target SHA-256: 21e01ccd80e3cc3024101dd1f9df56180cdf269868f6024373763845a1b2e086
- Ghidra version: 12.2 (REA static-analysis provider, interactive session)
- Analysis date: 2026-11-29; revised 2026-12-01 after evidence-integrity audit
- Headless command line: not recorded for the original interactive REA session; PE structure, imports and entropy measured with the independent Python parser in tools/analyze_binary.py
- Raw section table: deep-dive/evidence/01-craft-anything/pe-parse.json
