# How I Work

## The four-stage engagement model

Every engagement - whether a legacy binary assessment for an MSP or a competitive intelligence brief for a SaaS founder - follows the same four stages. The order is fixed. Nothing is analysed before scope and authorisation are settled in writing.

---

## Stage 1 - Scope

**Goal: define exactly what will and will not be examined, before any file is transferred.**

A scope call is not required. Scope is agreed in writing - a short exchange is sufficient.

The scope record contains:

| Item | Detail |
|---|---|
| Objective | The single question the engagement must answer |
| Files in scope | Exact filenames, sizes and SHA-256 hashes of everything to be analysed |
| Explicitly out of scope | Anything not listed is not examined |
| Deliverable format | Written report, defined sections, defined length |
| Timeline | Usually five business days from receipt of files |
| Authorisation | Who owns the software, and on what basis they may authorise analysis |
| Restrictions | e.g. static analysis only; no execution; no network access |

**What is declined at this stage:** malware analysis, DRM or licence circumvention, software the client cannot show they own, and live security testing without the system owner's written authorisation. If the objective requires any of those, the engagement does not proceed.

**Why scope comes first:** an assessment without a defined question produces an interesting document nobody can act on. The question determines what is examined and what is ignored.

---

## Stage 2 - NDA and Authorisation

**Goal: establish the legal basis for examining someone else's software.**

Two documents are exchanged before any file is opened:

1. **A mutual NDA** - standard, no unusual terms. Where the client has their own, theirs is used.
2. **A written authorisation attestation** - the client confirms they own the software, or hold the copyright holder's written permission to have it analysed, and that they are authorising this specific analysis of these specific files.

**The attestation is not optional and not negotiable.** A copy of a program is not evidence of the right to analyse it. The attestation records who owns the software, what is authorised, the scope, and the date.

**Handling of client material:**

- Files are received through a private transfer, never through a public link.
- They are stored only on an encrypted, non-synced working directory.
- They are deleted after delivery unless the client asks otherwise in writing.
- Nothing from a client engagement appears in a portfolio, a case study, or any public material - ever.

---

## Stage 3 - Isolated Analysis

**Goal: establish what the software is and does, without risk to the client or the analyst.**

All analysis takes place in a dedicated virtual machine, snapshotted before each engagement and reverted afterwards. The analysis host is network-isolated. Where execution is permitted by the scope, it happens inside that environment only, with a fresh snapshot for each run.

### Static analysis (always performed)

| Step | What is established |
|---|---|
| Hash and identity | SHA-256, size, format, architecture, subsystem, build timestamp |
| Structure | Section table, virtual and raw sizes, per-section entropy |
| Protection assessment | Packing or obfuscation indicators - entropy, import table integrity, section names |
| Dependencies | Imported DLLs and functions, plus libraries referenced by string or loaded dynamically |
| Metadata | Embedded version information, company, product, compiler fingerprint |
| Strings | Extracted and de-duplicated strings, including paths, endpoints and protocol names |
| Managed code check | Whether the binary is .NET or another managed runtime, which changes the entire approach |

### Dynamic analysis (only where the scope permits)

| Step | What is established |
|---|---|
| Execution trace | Entry-point behaviour, module loading, child processes |
| File and registry access | What the software reads and writes on the host |
| Network behaviour | Endpoints contacted, protocol, timing |
| Runtime verification | Whether a static finding actually manifests when the program runs |

### Deep analysis (when the question requires it)

| Tool | Use |
|---|---|
| Ghidra | Disassembly, decompilation to pseudocode, control-flow and call-graph recovery |
| x64dbg | Dynamic debugging, breakpoints, runtime state inspection |
| REA | Structured binary analysis and evidence-bound reporting |
| Python | PE parsing, hashing, entropy calculation, string extraction, report generation |

**Evidence discipline during analysis:**

- Every finding is recorded against the file hash it came from.
- Every code-level finding is recorded against an address or offset.
- Every statement is labelled **Observed**, **Inferred** or **Uncertain**.
- An Observed finding is one directly read from the file. An Inferred finding is a conclusion drawn from evidence. An Uncertain finding is one the evidence cannot settle - and it is written down as such rather than omitted.

---

## Stage 4 - Evidence Report

**Goal: deliver a written document the client can act on and can verify.**

The report is structured so a non-technical decision-maker can read the verdict, and a technical reviewer can check every claim.

### Report structure

| Section | Purpose |
|---|---|
| File identity | SHA-256, size, format, build timestamp - the anchor for every other finding |
| Executive summary and verdict | Plain-language answer to the scoped question, with the verdict stated plainly |
| Build characteristics | Architecture, compiler, subsystem, managed or native |
| Protection assessment | Packing and obfuscation status, with the measurements behind it |
| Dependency map | Every external requirement, and what it implies |
| Findings | Numbered, each labelled Observed / Inferred / Uncertain, each with its evidence |
| Feasibility verdict | What is recoverable, what is not, and what the next stage would cost |
| What was not established | Explicit statement of the limits of the analysis |
| Method and tooling | What was done and with what |

### Delivery terms

- **Five business days** from receipt of files and signed authorisation.
- **One correction round** included - factual corrections or clarifications, at no charge.
- Delivered as a PDF, with an editable version on request.
- **A written statement of what the analysis cannot tell you** appears in every report. This is not a disclaimer to hide behind; it is what makes the rest of the report credible.

### What is never claimed

A compiled binary does not contain its original source code. Decompilation produces pseudocode. Any reconstruction is new work based on observed behaviour. No report will claim to return a client's original source code, and no report will guarantee behavioural equivalence.

---

## Timeline at a glance

| Day | Stage |
|---|---|
| Day 0 | Scope agreed in writing; NDA and authorisation exchanged |
| Day 1 | Files received and hashed; analysis begins in the isolated environment |
| Days 1-4 | Static analysis; dynamic analysis where permitted; deep analysis where required |
| Day 5 | Report written, reviewed and delivered |
| Day 5+ | One correction round |

---

## Summary

```
1. SCOPE             what is examined, what is excluded, what question is answered
2. NDA               written authorisation before any file is opened
3. ISOLATED ANALYSIS hash-bound findings, every claim labelled Observed/Inferred/Uncertain
4. EVIDENCE REPORT   a document that can be acted on and independently verified
```

The process is deliberately narrow. The value is not in analysing everything - it is in answering the specific question with evidence that survives scrutiny.
