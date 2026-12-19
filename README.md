# Alexander Sterling

## Reverse Engineering & Binary Assessment Specialist

I take apart Windows binaries and produce evidence-linked reports that answer one question: what is actually inside this software, and what can be done with it. Every technical finding in a sample report is bound to a file hash; code-level findings also give a function address.

---

## Services

### Service 1 - Legacy Binary Assessment

**For IT managed service providers carrying an application whose original vendor no longer exists.**

When a client's business still runs on software whose source code is gone, the MSP inherits a liability: no vendor support, no documentation, no safe path to change. This service establishes, in writing and from the binary itself, what the software does, what it depends on, whether it is protected against casual inspection, and whether restoration, migration or replacement is technically feasible - before anyone commits to a rebuild.

**Deliverable:** a written assessment containing file identity and integrity hashing, static build characteristics, packing and obfuscation assessment, dependency mapping, functional inventory, and a feasibility verdict with an indicative scope. Typically five business days.

**Commercial value to the MSP:** replaces an open-ended discovery engagement with a fixed-fee, fixed-term assessment that can be shown to the end client and used to justify the next phase.

---

### Service 2 - Competitive Tech Intelligence

**For SaaS founders, product leaders and investors verifying what a competitor's technology actually does.**

Marketing pages describe intent. Binaries describe implementation. This service examines a competitor product the client legitimately possesses and reports on the gap between the two: architecture, framework and runtime fingerprint, third-party dependencies, licensing and attribution, and any capability present in the software that is absent from the vendor's public claims.

**Deliverable:** a written intelligence brief containing an executive summary, architecture and dependency findings, a licensing and attribution check, a claim-by-claim verification table, and a strategic implication section. Typically five business days.

**Commercial value to the client:** replaces speculation and sales-call inference with verifiable statements about a competing product, suitable for internal strategy or investor due diligence.

---

<a id="pricing"></a>

## Pricing & Engagement

| Tier | Engagement | Fee | Contents | Turnaround |
|---|---|---|---|---|
| 1 | Binary Triage & Feasibility Brief | $99–$199 | Identity, packing/entropy, dependency map, feasibility verdict | 24–72h |
| 2 | Legacy Binary Assessment | $299–$499 | Full static + scoped dynamic, evidence-linked report, rebuild-feasibility verdict | 3–5 days |
| 3 | Deep Reconstruction Feasibility / Competitive Tech Intelligence | $600–$6,000 | Scoped decompilation, data-format recovery, due-diligence brief. Quoted after triage. | Quoted after triage |

Triage is the entry point; higher tiers are quoted only after the triage verdict.

---

## Worked Engagement Scenarios

| Scenario | Sector | Focus |
|---|---|---|
| [Worked Engagement Scenario 01 - Legacy Recovery](case-studies/case-study-01-legacy-recovery.md) | Managed services | Dead vendor, locked database, no source code |
| [Worked Engagement Scenario 02 - Competitive Intelligence](case-studies/case-study-02-competitive-intel.md) | SaaS | Verifying a competitor's proprietary AI claim |

---

## Sample Deliverables

Both samples were generated from a genuine open-source Windows binary, analysed on this machine. Hash values, section entropies, import counts and string statistics are measured values, not illustrative figures.

| Report | Subject | Pages |
|---|---|---|
| [Sample Legacy Binary Assessment](samples/Sample_Legacy_Binary_Assessment.pdf) | PuTTY plink.exe 0.85 (MIT licence) | 5 |
| [Sample Competitive Tech Intel](samples/Sample_Competitive_Tech_Intel.pdf) | PuTTY plink.exe 0.85 (MIT licence) | 4 |

**Verified subject file**

```
File          plink.exe (PuTTY suite, Release 0.85)
SHA-256       969f36879d5716aa1a9811f43a6a6510e8f08372dbeb9695b810b9c776f39c75
Size          1,036,448 bytes
Format        PE32+, x86-64, Windows Console
Compiled      2026-08-14T05:56:03Z
Sections      9
Max entropy   6.4695 (not packed)
Imports       3 DLLs, 153 functions
Strings       6,336 total, 3,889 unique
Licence       MIT (Simon Tatham, Copyright 1997-2026)
```

---

### Deep-Dive Demonstrations

Three further reports go beyond the format samples above and show the analysis pipeline at depth. Each ships with its own evidence bundle.

| Report | Subject | Focus |
|---|---|---|
| [Annotated Static Analysis Demonstration - craft-anything-cli.exe](deep-dive/craft-anything-cli-reconnaissance-brief.pdf) | 38 MB Rust PE, 7 sections, 16 imported modules, 235 functions | Capability profiling by import group. The craft-anything demo is a PE header + import-table capability profile; no function-level Rust decompilation was performed. |
| [Annotated Static Analysis Demonstration - decompile.exe](deep-dive/decompile-exe-annotated-static-analysis.pdf) | Ghidra 12.2 decompile.exe, 6,477 procedures, 2,773 strings | Three MSVC initializer functions with raw decompiler pseudocode. The decompile.exe demo proves real Ghidra decompilation and MSVC std::string layout identification. |
| [Real Logic Analysis - loop, branch and struct access](deep-dive/real-logic-analysis.pdf) | Ghidra 12.2 decompile.exe, function FUN_140049bf0 at 0x140049bf0 (30 instructions) | Disassembly bytes and decompiled pseudocode side by side, with loop, conditional branch and pointer/struct access annotated OBSERVED/INFERRED, callers and callees, and the exact headless command line and SHA-256 for reproduction. |

[Evidence bundle](deep-dive/evidence/) - manifests, PE parse, per-function pseudocode, the Ghidra headless re-verification output and analysis logs for all three demonstrations.

The plink sample figures were independently reproduced by a separate parser implementation (no shared code) with zero diff - see tools/independent_repro_plink.py. Run tools/verify_evidence.py to re-derive hash, size, entropy, section and import counts from each target binary.

---

## Tech Stack

| Category | Tooling |
|---|---|
| Static disassembly and decompilation | Ghidra |
| Dynamic analysis and debugging | x64dbg |
| Automated binary analysis and reporting | REA |
| PE structure, imports, entropy and string extraction | Python (pefile, hashlib) |
| Evidence handling and report generation | Python (reportlab) |
| Isolated execution environment | Dedicated virtual machine, snapshotted |

---

## Ethics & Boundaries

This practice operates inside a defined scope. The boundaries are not marketing language; they determine which engagements are accepted.

**Accepted**
- Analysis of software the client owns, or holds written authorisation to have analysed.
- Legacy and orphaned business software with no available source code.
- Competitor products the client legitimately licenses or possesses.
- Due diligence verification of technical claims made by a third party.

**Not accepted**
- Malware analysis, or analysis of any sample suspected of being malicious.
- DRM, licence, activation or anti-tamper circumvention of any kind.
- Software the client does not own and cannot demonstrate authorisation to analyse.
- Cracks, keygens, cheats, or modifications intended to defeat licensing.
- Live security testing of systems without written authorisation from the system owner.

**How authorisation is handled**

A written attestation is required before any file transfer. A copy of a program is not, by itself, evidence of the right to analyse it. The attestation records who owns the software, what is being authorised, and the date.

**What is never claimed**

A compiled binary does not contain its original source code. Decompilation produces pseudocode. Any reconstruction is new work based on observed behaviour. No report will claim to return a client's original source, and no report will guarantee behavioural equivalence.

---

## Contact

| Channel | Detail |
|---|---|
| Email | alexandersterling.consulting@proton.me |
| Booking | [LinkedIn](https://www.linkedin.com/in/alexander-sterling-9606ba2ab) |
| Response time | Within one business day |
| Working hours | Asynchronous; written communication preferred |

Email your file's SHA-256 and the one question you need answered — reply within one business day with a fixed-fee quote.

---

## Methodology

[How I Work](methodology/how-i-work.md) - the four-stage engagement model: Scope, NDA, Isolated Analysis, Evidence Report.

---

## Repository Notes

- samples/ - generated assessment reports, built from a real open-source binary by tools/generate_samples.py
- case-studies/ - worked engagement scenarios (hypothetical, no client data)
- methodology/ - the engagement process
- tools/ - the analysis and reporting scripts used to produce the samples

All sample material was produced from legally redistributable open-source software. No client data appears in this repository.
