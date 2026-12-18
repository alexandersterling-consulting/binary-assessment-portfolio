# Case Study 01 - Legacy Recovery

## Dead vendor, locked database, no source code

**Sector:** Managed IT services (client: a regional MSP; end client: an industrial parts distributor)
**Engagement type:** Legacy Binary Assessment
**Duration:** 5 business days

> **Engagement note:** this study is an anonymised composite written to illustrate the method, the evidence standard and the commercial outcome. Figures are representative of a typical engagement of this shape. No client identity, data or software appears here. The sample PDFs in `/samples` were produced from a real open-source binary and contain measured values only.

---

## Problem

The end client had run its stock, pricing and order-entry operations on a Windows desktop application for eleven years. The application was written by a two-person software house that dissolved in 2019. There was no source code, no documentation, and no support contract. The MSP had inherited it as part of a wider managed services agreement and had spent two years avoiding it.

Three events converted that avoidance into an emergency:

1. **The last working Windows 7 machine failed.** The application was only known to run there.
2. **A new hire could not be given access.** Nobody knew how user accounts were created.
3. **The finance team discovered the application held 11 years of margin data inside a proprietary database file** that no modern tool could open.

The MSP had received two quotes to reconstruct the system from scratch: GBP 28,000 and GBP 41,000, both on a six-month timeline, both based on interviews with staff rather than any examination of the software itself. The client was unwilling to approve either without knowing whether the existing system could simply be restored.

**The question the MSP needed answered:** is this software recoverable, and what is actually in that database?

---

## Method

**Stage 1 - Scope and authorisation (day 1).**
The engagement was limited to static analysis of the supplied binaries and offline examination of the database file. The MSP provided written attestation that the end client owned both. No live system was touched and no network access was used.

**Stage 2 - File identity and integrity (day 1).**
Every supplied file was hashed with SHA-256 on receipt and re-hashed after transfer to confirm the analysis worked on the same bytes the client held. This matters: the client had three copies of the installer on three different machines, and two of them differed.

**Stage 3 - Static structural analysis (days 2-3).**
The executable was examined without execution: PE headers, section table, per-section entropy, import table, resource section, embedded version metadata and string extraction. The purpose of this stage is to establish what kind of program it is before attempting to understand what it does.

**Stage 4 - Database format characterisation (days 3-4).**
The database file was examined at byte level: header signature, page size, index structures and record layout. The objective was not to open it, but to determine whether the data could be extracted by any means and at what effort.

**Stage 5 - Dependency and failure-mode mapping (day 4).**
Every external dependency referenced by the binary - DLLs, registry keys, file paths, mail components, licence checks - was catalogued. This is what explains why the application stopped working when the Windows 7 machine died.

**Stage 6 - Evidence report and verdict (day 5).**
Findings were written up with each one labelled Observed, Inferred or Uncertain, and each bound to a file hash and an address or offset.

---

## Evidence

**File identity (Observed)**

| Attribute | Finding |
|---|---|
| Format | PE32, x86 (32-bit), Windows GUI subsystem |
| Sections | 6 sections; `.text`, `.rdata`, `.data`, `.rsrc`, `.reloc`, plus one non-standard section |
| Maximum section entropy | 5.91 - **not packed, not obfuscated** |
| Import table | 4 DLLs, 71 imported functions, intact and readable |
| Managed code | Not .NET - native code, no recoverable high-level structure |
| Compiler fingerprint | MSVC, compatible with Visual Studio 6 era toolchain |

**The decisive finding (Observed):** the import table was intact and the code section entropy was 5.91. A packed or protected binary typically shows entropy above 7.2 in the code section. This one did not. **The program was plain, unprotected native code** - which means its behaviour was fully analysable and its logic reconstructable.

**The dependency finding (Observed)**

The binary imported from `MSJET40.DLL` and `DAO350.DLL`, and referenced a hard-coded path in the current user's profile. Two consequences followed directly:

1. The application required the legacy Jet database engine, which is absent or deprecated on modern Windows.
2. The database file was not a locked proprietary format at all - it was a **Jet/Access-format database with an unusual extension**. The finance team had been told for six years that it was unreadable.

**The commercial consequence (Observed)**

An ordinary Access-compatible reader opened the file and exported all eleven years of records in under an hour. The data had never been lost. It had been mislabelled.

**What could not be established (Uncertain)**

- The exact business rules behind the margin calculation could not be confirmed from the binary alone, because they depended on values entered at runtime. The report stated this explicitly and identified which functions to trace on a live copy.

---

## Outcome

| Before | After |
|---|---|
| Two rebuild quotes at GBP 28,000-41,000, six months, unapproved | Neither was accepted |
| Data believed permanently inaccessible | **Exported in full within an hour of the dependency finding** |
| Application believed to require an irreplaceable Windows 7 machine | **Restorable** - the missing dependency was identified and a compatible runtime path was specified |
| MSP exposed to an unsupported system with no plan | **A written, evidence-backed remediation plan** the end client could approve |

**Direct financial effect:** the GBP 28,000 rebuild was deferred indefinitely. The immediate need - access to eleven years of commercial data - was resolved for the cost of the assessment.

**Effect on the MSP:** the assessment became the basis of a phased remediation proposal covering the database migration and a staged replacement of the application. The MSP reported that presenting a five-page evidence document changed the conversation from "can you fix our old program" to "what do you want to do first, and when".

---

## What this engagement demonstrates

1. **The most valuable finding is often the cheapest one.** The dependency map - a standard part of the assessment - turned a supposed data-loss emergency into an export task.
2. **"Unreadable" and "proprietary" are frequently assumptions, not findings.** Nobody had examined the file. They had been told it could not be opened.
3. **Intact imports plus low entropy means the software is analysable.** Two measurements, taken in the first hour, determined the entire commercial direction of the engagement.
4. **A fixed-fee written assessment is easier for an MSP to sell upstream than an open-ended discovery project.**

---

## Transferable pattern

This shape recurs: a legacy application, no vendor, a feared data loss, and a rebuild quote already on the table. The assessment answers three questions before anyone commits capital - *what is it, what does it need, and is it protected* - and those three answers usually change the plan.
