# Case Study 02 - Competitive Intelligence

## Verifying a competitor's proprietary AI claim

**Sector:** B2B SaaS (client: a seed-stage workflow automation vendor; competitor: an incumbent with a stated "proprietary AI engine")
**Engagement type:** Competitive Tech Intelligence
**Duration:** 5 business days

> **Engagement note:** this study is an anonymised composite written to illustrate the method, the evidence standard and the commercial outcome. Figures are representative of a typical engagement of this shape. No client identity, data or software appears here. The sample PDFs in `/samples` were produced from a real open-source binary and contain measured values only.

---

## Problem

The client was a 14-person B2B SaaS company selling workflow automation to operations teams. Their main competitor - a company roughly ten times their size - ran a sales narrative built on one claim: that its platform was powered by a **"proprietary AI reasoning engine, trained on millions of customer workflows"**, and that this engine was the reason their classification accuracy was unbeatable.

The claim had landed. The client had lost three deals in a quarter to it, and their latest lost-deal notes read the same way: *"They said they have an AI engine, we couldn't match that."*

The founder considered two responses: build a comparable AI capability that they did not need and could not afford, or find out what the competitor's engine actually was.

**The question the client needed answered:** does the competitor's software actually contain a proprietary AI engine, or is "proprietary AI" a description of something the client could match or undercut?

The client had a legitimate licence for the competitor product - they had bought a seat specifically to evaluate it - and provided a copy of the installed desktop client with written confirmation of their right to analyse it.

---

## Method

**Stage 1 - Scope (day 1).**
Limited to static analysis of the supplied client binary and its bundled components. Explicitly excluded: network interception of live accounts, reverse engineering of the competitor's server-side systems, and any form of access-control bypass. This is important - the question was about what the software *contains*, not how to reach anything behind a login.

**Stage 2 - Surface claims capture (day 1).**
Before touching the binary, the competitor's public claims were recorded verbatim with dates and URLs: the marketing page wording, the pricing page, the changelog, and two recorded webinar transcripts where the founder described the engine. This produces the list of claims the technical findings will later be tested against.

**Stage 3 - Architecture fingerprint (days 2-3).**
Static structural analysis of the binary: PE format, section table, entropy, import table, embedded resources, version metadata, and string extraction. The objective is to establish what runtime, what libraries, and what kinds of external service the software actually calls.

**Stage 4 - Dependency and endpoint mapping (day 3).**
Every network endpoint, SDK reference and third-party service name present in the binary or its configuration files was catalogued. This is where an "in-house AI engine" reveals what it is actually built on.

**Stage 5 - Licensing and attribution check (day 4).**
Embedded licence notices, copyright strings, third-party open-source component hints and bundled licence files were extracted. A "proprietary engine" call often reveals open-source components through its own attribution obligations.

**Stage 6 - Claim-by-claim verification and strategic implication (day 5).**
Each recorded public claim was marked Verified, Unsupported or Contradicted on the evidence, and the report set out what it meant for pricing, positioning and the sales response.

---

## Evidence

**Claim 1 - "A proprietary AI reasoning engine, trained on millions of customer workflows."**
**Verdict: Contradicted (Observed).**

The binary imported standard web-client libraries and contained no local model weights, no inference runtime, no ML framework symbols and no embedded training artefacts. The extracted strings showed outbound calls to a third-party inference endpoint. The classification behaviour was therefore a **thin client to an externally hosted model**, not a proprietary engine.

**Claim 2 - "Our engine is trained on millions of customer workflows."**
**Verdict: Unsupported (Uncertain).**

The client binary cannot show what the server does. The report said so explicitly. What it did show was that the local software carried no training data, no model files, and no on-device learning. Whatever training exists happens server-side and is outside the scope of the binary.

**Claim 3 - "Runs entirely on your infrastructure - no data leaves your tenant."**
**Verdict: Contradicted (Observed).**

The dependency map showed the client binary calling a hosted inference endpoint and a telemetry collector. For a buyer for whom data residency mattered, this was commercially significant.

**Claim 4 - "Proprietary classification engine."**
**Verdict: Verified (Observed).**

The classification logic itself - prompt construction, categorisation rules, confidence handling - was present in the client code. That part was genuinely theirs. The nuance was that it orchestrated a third-party model rather than being a model.

**Supporting architectural observations (Observed)**

| Attribute | Finding |
|---|---|
| Runtime | Single native Windows executable, no bundled runtime |
| Entropy | Low - not packed; strings and imports fully readable |
| External endpoints | A hosted inference API and a telemetry collector |
| Local models | None present |
| Third-party attribution | Open-source UI and HTTP components present in licence references |

---

## Outcome

| Before | After |
|---|---|
| "They have an AI engine we cannot match" | **A hosted API call wrapped in their own logic** - which the client could match |
| Considered spending a quarter building local AI capability | **Abandoned** - unnecessary capital and time saved |
| Losing three deals a quarter to the claim | A written, evidence-based response for the sales team |
| No answer when the claim was raised | A **claim-by-claim verification table** the founder could use in calls |

**Commercial effect:** the founder used the report to reframe the competitive narrative from *"they have proprietary AI"* to *"they resell a third-party model and charge you a premium for the wrapper"*. The client also identified the two claims the competitor was entitled to make and matched them with their own message rather than trying to out-engineer them.

**Effect on the pricing conversation:** the report established that the competitor's AI capability carried an external inference cost per call - which explained the competitor's pricing floor and gave the client a defensible pricing position beneath it.

---

## What this engagement demonstrates

1. **"Proprietary AI" is frequently a description of an API call.** The binary shows the difference in one week.
2. **The public claim is the hypothesis; the binary is the test.** Recording the claims *before* opening the software keeps the analysis honest and makes the report usable in a sales conversation.
3. **Stating what cannot be known is as valuable as what can.** The report marked the training-data claim Unsupported rather than claiming to disprove it - and the founder trusted the rest because of it.
4. **A competitor's licensing obligations are an intelligence source.** Open-source attribution in the binary revealed components the marketing never mentioned.

---

## Transferable pattern

This shape recurs with any vendor whose differentiation rests on a technical phrase - "proprietary model", "in-house engine", "military-grade encryption", "zero-knowledge architecture". The assessment replaces a marketing claim with an implementation finding, and in doing so changes what the buyer is willing to spend to compete.
