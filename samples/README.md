# Sample deliverables

Both reports were generated from one real, open-source Windows binary:

| Property | Value |
|---|---|
| File | plink.exe (PuTTY suite, Release 0.85) |
| Source | the.earth.li/~sgtatham/putty/latest/w64/plink.exe |
| Licence | MIT (Simon Tatham, Copyright 1997-2026) |
| SHA-256 | 969f36879d5716aa1a9811f43a6a6510e8f08372dbeb9695b810b9c776f39c75 |
| Size | 1,036,448 bytes |
| Format | PE32+, x86-64, Windows Console |
| Sections | 9 |
| Max section entropy | 6.4695 (not packed) |
| Static imports | 3 DLLs, 153 functions |
| Strings | 6,336 total, 3,889 unique |

Every figure in the PDFs is a measured value from this file. Nothing is illustrative.

## Reproduction

```
cd tools
python analyze_binary.py      # downloads the binary, writes plink-analysis.json
python generate_samples.py    # renders both PDFs from that JSON
```

## Why this subject

plink.exe is a genuine, widely used Windows command-line utility with a permissive licence,
which makes it safe to analyse and to publish findings about. It is used here as a stand-in
for a client-supplied binary. No client data appears in either report.

The same scripts run unchanged against a client binary; only the input file changes.
