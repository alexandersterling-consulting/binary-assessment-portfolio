#!/usr/bin/env python3
"""
generate_deep_dive.py - rebuild the two deep-dive demonstration PDFs.

Reads the evidence bundle under deep-dive/evidence/ and renders:
  deep-dive/craft-anything-cli-reconnaissance-brief.pdf
  deep-dive/decompile-exe-annotated-static-analysis.pdf

Corrections applied relative to the original reports:
  1. [YOUR NAME] placeholder replaced with Alexander Sterling (analyst field).
  2. Craft-anything section 7 pricing removed; replaced with a single line.
  3. References to 06-client-intake-and-authorisation.md and kit/evidence/... replaced
     with the local deep-dive/evidence/ bundle.
  4. Portfolio disclaimer added to the cover of both documents.
  5. No copyright symbol is emitted anywhere (plain word only) to avoid mojibake.
"""
import json
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DD = os.path.join(ROOT, "deep-dive")
EV = os.path.join(DD, "evidence")
A1 = os.path.join(EV, "01-craft-anything")
A5 = os.path.join(EV, "05-decompile-exe")

ANALYST = "Alexander Sterling"
DISCLAIMER = ("Self-directed demonstration. No client data. "
              "Target is open-source / analyst-owned.")

M1 = json.load(open(os.path.join(A1, "manifest.json"), encoding="utf-8"))
PE1 = json.load(open(os.path.join(A1, "pe-parse.json"), encoding="utf-8"))
M5 = json.load(open(os.path.join(A5, "manifest.json"), encoding="utf-8"))
P_1000 = json.load(open(os.path.join(A5, "pseudocode-FUN_140001000.json"), encoding="utf-8"))
P_10C0 = json.load(open(os.path.join(A5, "pseudocode-FUN_1400010c0.json"), encoding="utf-8"))
P_1180 = json.load(open(os.path.join(A5, "pseudocode-FUN_140001180.json"), encoding="utf-8"))

NAVY = colors.HexColor("#0F172A")
ACCENT = colors.HexColor("#0EA5E9")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
CODEBG = colors.HexColor("#0B1220")
GREEN = colors.HexColor("#047857")
AMBER = colors.HexColor("#B45309")

BASE = getSampleStyleSheet()


def st(name, **kw):
    return ParagraphStyle(name, parent=BASE["Normal"], **kw)


S = {
    "h1": st("h1", fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=NAVY, spaceBefore=8, spaceAfter=6),
    "h2": st("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5, textColor=NAVY, spaceBefore=7, spaceAfter=3),
    "body": st("b", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1E293B"), spaceAfter=5),
    "small": st("sm", fontName="Helvetica", fontSize=8.2, leading=11.2, textColor=MUTED, spaceAfter=4),
    "cell": st("c", fontName="Helvetica", fontSize=8.4, leading=11, textColor=colors.HexColor("#1E293B")),
    "cellh": st("ch", fontName="Helvetica-Bold", fontSize=8.4, leading=11, textColor=colors.white),
    "mono": st("m", fontName="Courier", fontSize=8.2, leading=10.6, textColor=colors.HexColor("#1E293B")),
    "coverlab": st("cl", fontName="Helvetica-Bold", fontSize=7.4, leading=9.6, textColor=colors.HexColor("#94A3B8")),
    "coverval": st("cv", fontName="Helvetica", fontSize=8.8, leading=11.6, textColor=colors.HexColor("#E2E8F0")),
    "bullet": st("bu", fontName="Helvetica", fontSize=9.3, leading=12.8, textColor=colors.HexColor("#1E293B"),
                 leftIndent=9, spaceAfter=2),
    "code": st("cd", fontName="Courier", fontSize=7.1, leading=9.1, textColor=colors.HexColor("#E2E8F0")),
}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(txt, style="body"):
    return Paragraph(txt, S[style])


def table(rows, widths, header=True, zebra=True):
    data = []
    for r_i, row in enumerate(rows):
        out = []
        for cell in row:
            style = S["cellh"] if (header and r_i == 0) else S["cell"]
            out.append(Paragraph(esc(cell), style))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4),
    ]
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return t


def callout(title, text, colour=NAVY, bg=colors.HexColor("#F8FAFC")):
    inner = [[Paragraph(esc(title), S["cellh"])], [Paragraph(esc(text), S["cell"])]]
    t = Table(inner, colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, colour),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def bullets(items):
    return [P("&bull; " + esc(x), "bullet") for x in items]


def code_block(text):
    lines = text.split("\n")
    inner = [[Paragraph(esc(ln) if ln.strip() else "&nbsp;", S["code"])] for ln in lines]
    t = Table(inner, colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODEBG),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 7),
        ("TOPPADDING", (0, 1), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 0),
    ]))
    return t


def header_footer(canvas, doc, label):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.4)
    canvas.line(20 * mm, h - 15 * mm, w - 20 * mm, h - 15 * mm)
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, h - 12.6 * mm, ANALYST + "  |  " + label)
    canvas.drawRightString(w - 20 * mm, h - 12.6 * mm, "Annotated static analysis demonstration")
    canvas.line(20 * mm, 14 * mm, w - 20 * mm, 14 * mm)
    canvas.drawString(20 * mm, 10 * mm, "Self-directed demonstration. No client data.")
    canvas.drawRightString(w - 20 * mm, 10 * mm, "Page " + str(doc.page))
    canvas.restoreState()


def draw_cover(canvas, doc, kicker, title_lines, subtitle, band_mm=118):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - band_mm * mm, w, band_mm * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.rect(0, h - band_mm * mm - 3 * mm, w, 3 * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.setFont("Helvetica-Bold", 8.2)
    canvas.drawString(20 * mm, h - 30 * mm, kicker.upper())
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 25)
    y = h - 52 * mm
    for line in title_lines:
        canvas.drawString(20 * mm, y, line)
        y -= 11.5 * mm
    canvas.setFillColor(colors.HexColor("#CBD5E1"))
    canvas.setFont("Helvetica", 10.5)
    canvas.drawString(20 * mm, y - 5 * mm, subtitle)
    canvas.restoreState()


def cover_flow(rows, band_mm=118):
    flow = [Spacer(1, band_mm * mm)]
    flow.append(P("SUBJECT", "coverlab"))
    flow.append(Spacer(1, 1.5 * mm))
    tbl = [[Paragraph(esc(k), S["coverlab"]), Paragraph(v, S["coverval"])] for k, v in rows]
    t = Table(tbl, colWidths=[34 * mm, 136 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
    ]))
    flow.append(t)
    flow.append(Spacer(1, 6 * mm))
    flow.append(callout("DISCLAIMER", DISCLAIMER, colour=AMBER, bg=colors.HexColor("#FFFBEB")))
    flow.append(Spacer(1, 4 * mm))
    flow.append(P("Prepared by: " + ANALYST, "small"))
    return flow


def build(path, kicker, title_lines, subtitle, subject_rows, label, content):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=22 * mm, bottomMargin=20 * mm,
        title=kicker, author=ANALYST, subject=label,
    )
    frame = Frame(20 * mm, 20 * mm, A4[0] - 40 * mm, A4[1] - 44 * mm, id="main")
    cover_frame = Frame(20 * mm, 16 * mm, A4[0] - 40 * mm, A4[1] - 30 * mm, id="cover")

    def on_cover(c, d):
        draw_cover(c, d, kicker, title_lines, subtitle)

    def on_page(c, d):
        header_footer(c, d, label)

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=on_cover),
        PageTemplate(id="body", frames=[frame], onPage=on_page),
    ])
    story = cover_flow(subject_rows)
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())
    story += content()
    doc.build(story)


# ------------------------------------------------- CRAFT-ANYTHING REPORT

def craft_content():
    c = []
    c.append(P("What this document is - and is not", "h1"))
    c.append(P(
        "<b>What this document is:</b> an annotated static analysis demonstration. It demonstrates "
        "evidence-linked analysis of a binary the analyst is entitled to examine - every claim is "
        "bound to a hash and a raw tool output.", "body"))
    c.append(P(
        "<b>What this document is NOT:</b> it is not a commercial source-recovery deliverable, and it "
        "does not recover, reconstruct, or claim to recover the author's original source code. A "
        "compiled binary does not contain its original source; decompilers produce pseudocode and "
        "assembly. What follows is observation of a compiled artefact, with inferences labelled.", "body"))

    c.append(P("Label convention", "h2"))
    c.append(table([
        ["Label", "Meaning"],
        ["OBSERVED", "Read directly from raw evidence (file bytes, tool output) this session"],
        ["INFERRED", "An analyst interpretation; the basis is stated"],
        ["UNCERTAIN", "Cannot be confirmed from available evidence"],
    ], [32 * mm, 138 * mm]))

    c.append(P("1. Executive summary", "h1"))
    c.append(P(
        "The submitted binary is a 64-bit Windows PE executable built in Rust, approximately 38 MB, "
        "that is not packed or obfuscated (OBSERVED: entropy 6.3819; complete import table; no packer "
        "section signatures). Static evidence supports proceeding to a scoped "
        "reconstruction-feasibility assessment: standard toolchain layout, intact loader metadata, "
        "no anti-analysis indicators.", "body"))
    c.append(P(
        "Assessment: suitable for scoped analysis and - if the owner authorises it - a scoped "
        "reconstruction of one subsystem (INFERRED, based on the observations above). This is a "
        "statement about understanding the binary, not about recovering original source.", "body"))

    c.append(P("2. Artifact identity", "h1"))
    ident = M1["identity"]
    c.append(table([
        ["Property", "Value", "Label"],
        ["File name", ident["file_name"], "OBSERVED"],
        ["SHA-256", ident["sha256"], "OBSERVED"],
        ["Size", "{:,} bytes ({}) MiB".format(ident["size_bytes"], ident["size_mib"]), "OBSERVED"],
        ["Container", ident["container"], "OBSERVED"],
        ["Architecture", ident["architecture"] + " (machine " + ident["machine"] + ")", "OBSERVED"],
        ["Compile timestamp", ident["compile_timestamp"] + " (PE header field)", "OBSERVED"],
        ["Image base", ident["image_base"], "OBSERVED"],
        ["Sections", "7: " + " ".join(ident["sections"]), "OBSERVED"],
    ], [40 * mm, 96 * mm, 34 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("The SHA-256 above is the chain-of-custody reference. Every finding in this report is "
               "bound to that exact byte image.", "small"))

    c.append(P("3. Packing and anti-analysis assessment", "h1"))
    pr = M1["protection"]
    c.append(table([
        ["Check", "Result", "Meaning", "Label"],
        ["Shannon entropy (whole file)", str(pr["whole_file_entropy_shannon"]),
         "Below the ~7.2 packed/encrypted heuristic", "OBSERVED"],
        ["Import table", "Complete and readable", "Loader metadata not stripped", "OBSERVED"],
        ["Section layout", "Standard MSVC/Rust layout", "No packer stub signatures found", "OBSERVED"],
        ["Commercial protectors", "Themida, VMProtect, Enigma", "None detected in outer layer", "OBSERVED (absence in static layer)"],
    ], [42 * mm, 44 * mm, 54 * mm, 30 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Conclusion: the outer layer is not packed (INFERRED from the three observations above). "
               "Runtime-generated or decrypted code, if any exists, is outside static scope (UNCERTAIN).", "small"))

    c.append(PageBreak())
    c.append(P("4. Capability profile (from the import table)", "h1"))
    c.append(P("{} imported modules, {} imported functions (OBSERVED, parsed from the PE import "
               "directory). Grouped by capability:".format(
                   M1["capability_profile"]["imported_modules"],
                   M1["capability_profile"]["imported_functions"]), "body"))
    rows = [["Capability", "Modules", "Evidence"]]
    for g in M1["capability_profile"]["groups"]:
        rows.append([g["capability"], ", ".join(g["modules"]), g["evidence"]])
    c.append(table(rows, [38 * mm, 58 * mm, 74 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Interpretation (INFERRED): the binary performs network requests, handles TLS, and can "
               "render a desktop UI - consistent with an application that inspects and rebuilds "
               "software. Import presence indicates linkage, not that any code path is reachable at "
               "runtime (OBSERVED limitation of static import analysis).", "small"))

    c.append(P("5. Export surface", "h1"))
    c.append(P("The image declares no export directory - it exports nothing by name or ordinal "
               "(OBSERVED). This is expected for a standalone executable and confirms it is an "
               "application, not a library or DLL.", "body"))

    c.append(P("6. Feasibility assessment (for scoped understanding - original source is not present)", "h1"))
    c.append(table([
        ["Factor", "Assessment", "Label"],
        ["Language / toolchain", "Rust (MSVC target) - structured code, some inlining to expect", "OBSERVED (toolchain markers) + INFERRED (inlining extent)"],
        ["Symbols", "Stripped - increases effort, does not block static analysis", "OBSERVED"],
        ["Packing", "None in outer layer - favourable", "OBSERVED"],
        ["Verification path", "Behavioural comparison against the original is possible if both run", "INFERRED"],
        ["Scope for a first engagement", "One subsystem, agreed in advance, quoted after triage", "-"],
    ], [44 * mm, 84 * mm, 42 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Verdict: a scoped reconstruction of one subsystem is worth assessing. The original "
               "source code is not present in this binary and is not claimed to be recoverable; a "
               "reconstructed implementation would be new work based on observed behaviour.", "small"))

    c.append(P("7. Recommended next steps", "h1"))
    c.append(P("Pricing follows the standard engagement ladder; see root README Services.", "body"))

    c.append(PageBreak())
    c.append(P("8. Method and limitations", "h1"))
    c.append(P("<b>Tools:</b> static PE parsing (independent Python header/import/entropy parser) and "
               "REA static analysis (Ghidra 12.2 provider) on the analyst's machine. Evidence binding: "
               "all findings tied to SHA-256 {}.".format(ident["sha256"]), "body"))
    c.append(P("Limitations:", "h2"))
    c += bullets(M1["limitations"])
    c.append(Spacer(1, 2 * mm))
    c.append(P("Authorisation: this demonstration uses a binary the analyst is entitled to examine. "
               "For client engagements, written authority to analyse is required before any transfer "
               "of materials (see deep-dive/evidence/).", "body"))

    c.append(P("9. Evidence appendix", "h1"))
    c.append(P("Raw evidence files (deep-dive/evidence/01-craft-anything/):", "body"))
    c.append(table([
        ["File", "Contents"],
        ["manifest.json", "Full identity, sections, timings, tool list"],
        ["pe-parse.json", "PE header parse: machine, timestamp, 7-section table, 16 DLLs / 235 imports"],
        ["analysis-log.md", "Method, measurements, audit revision and limitations"],
    ], [46 * mm, 124 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Reproducibility: every number above can be re-derived from the file at the hashed path "
               "with the documented parser; no figure in this report originates from another target.", "small"))
    c.append(Spacer(1, 3 * mm))
    c.append(P("Demonstration document. Produced with static analysis on the analyst's own machine.", "small"))
    return c


# --------------------------------------------- DECOMPILE.EXE REPORT

def decompile_content():
    c = []
    c.append(P("1. What this document is - and is not", "h1"))
    c.append(P("This document:", "h2"))
    c += bullets([
        "demonstrates evidence-linked static analysis - every statement is bound to a function address, a hash, and a raw decompiler output;",
        "covers three functions (FUN_140001000, FUN_1400010c0, FUN_140001180);",
        "contains raw decompiler pseudocode with analyst annotation, each statement labelled OBSERVED, INFERRED, or UNCERTAIN.",
    ])
    c.append(P("This document does NOT:", "h2"))
    c += bullets([
        "contain a maintainable reconstruction;",
        "contain a working rebuild;",
        "contain differential behavioural testing;",
        "claim to recover the original source code. Decompiled output is pseudocode generated by a decompiler - it is not the author's original source.",
    ])
    c.append(Spacer(1, 1 * mm))
    c.append(P("Target choice: the target is Ghidra's own decompile.exe, distributed under the Apache "
               "License 2.0 with its source public, chosen for legal clarity and reproducibility. Any "
               "client engagement begins with signed authority to analyse (see deep-dive/evidence/).", "body"))

    c.append(P("2. Label convention", "h2"))
    c.append(table([
        ["Label", "Meaning"],
        ["OBSERVED", "Read directly from raw evidence (decompiler output, file bytes, tool output)"],
        ["INFERRED", "An analyst interpretation; the basis is stated in the note"],
        ["UNCERTAIN", "Cannot be confirmed from available evidence"],
    ], [32 * mm, 138 * mm]))

    c.append(P("3. Target identity", "h1"))
    i5 = M5["identity"]
    c.append(table([
        ["Property", "Value", "Label"],
        ["File", i5["file"], "OBSERVED"],
        ["SHA-256", i5["sha256"], "OBSERVED"],
        ["Format / arch", i5["format"] + " / " + i5["architecture"] + " (machine " + i5["machine"] + ")", "OBSERVED"],
        ["Compile timestamp", i5["compile_timestamp"] + " (PE header field)", "OBSERVED"],
        ["Image base", i5["image_base"], "OBSERVED"],
        ["PE sections (file header)", "5: " + " ".join(i5["pe_sections"]), "OBSERVED"],
        ["Ghidra segments (analysis view)", "7: " + i5["ghidra_segments_detail"], "OBSERVED"],
        ["Imported DLLs / functions", "{} / {}".format(i5["imported_dlls"], i5["imported_functions"]), "OBSERVED"],
        ["Procedures (Ghidra)", "{:,}".format(i5["procedures"]), "OBSERVED"],
        ["Strings (Ghidra)", "{:,}".format(i5["strings"]), "OBSERVED"],
    ], [46 * mm, 96 * mm, 28 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(callout("AUDIT NOTE (2026-12-01)", M5["audit_note"], colour=AMBER, bg=colors.HexColor("#FFFBEB")))

    c.append(PageBreak())
    c.append(P("4. Scope", "h1"))
    c.append(P("A whole-binary rewrite is never the first engagement. This sample analyses the "
               "static-initialization subsystem - the compiler-generated functions that construct "
               "global std::string objects before main() runs. That subsystem is chosen deliberately: "
               "it is self-contained, mechanically checkable, and it demonstrates the pipeline on real "
               "MSVC C++ code.", "body"))
    rows = [["Function", "Address", "Target global"]]
    for f in M5["functions"]:
        rows.append([f["name"], f["address"], f["target_global"]])
    c.append(table(rows, [52 * mm, 52 * mm, 66 * mm]))

    c.append(P("5. Recovered code, with annotation", "h1"))
    c.append(P("The three bodies below are reproduced verbatim from the decompiler. Raw outputs: "
               "deep-dive/evidence/05-decompile-exe/pseudocode-FUN_*.json.", "body"))

    for title, data in [
        ("5.1 FUN_140001000 at 0x140001000 - constructs the global at DAT_1402640a8", P_1000),
        ("5.2 FUN_1400010c0 at 0x1400010c0 - constructs the global at DAT_140263fe0", P_10C0),
        ("5.3 FUN_140001180 at 0x140001180 - constructs the global at DAT_140263fb8", P_1180),
    ]:
        block = [P(title, "h2"), code_block(data["pseudocode"]), Spacer(1, 2 * mm)]
        c.append(KeepTogether(block))
        rows = [["Statement", "Value", "Label"]]
        for a in data["annotations"]:
            rows.append([a["statement"], a["value"], a["label"]])
        c.append(table(rows, [54 * mm, 54 * mm, 62 * mm]))
        c.append(Spacer(1, 3 * mm))
    c.append(PageBreak())

    c.append(P("6. Provenance rules applied (audit resolution, 2026-12-01)", "h1"))
    c.append(P("An earlier narrative mixed two snippets as if they described one object. The raw "
               "evidence shows they come from different functions:", "body"))
    rows = [["Claim", "Comes from", "Address"]]
    for r in M5["provenance_resolution"]:
        rows.append([r["claim"], r["comes_from"], r["address"]])
    c.append(table(rows, [86 * mm, 46 * mm, 38 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Both functions allocate their own local_38 frame slot; both store a canary-style value "
               "at [4]; each builds its own string object with its own length. Rules now enforced:", "body"))
    for n, r in enumerate(M5["provenance_rules"], 1):
        c.append(P("{}. {}".format(n, esc(r)), "bullet"))

    c.append(P("7. What this sample demonstrates / does not demonstrate", "h1"))
    rows = [["Demonstrates", "Evidence"]]
    for d in M5["demonstrates"]:
        rows.append([d["item"], d["evidence"]])
    c.append(table(rows, [52 * mm, 118 * mm]))
    c.append(Spacer(1, 2 * mm))
    rows = [["Does NOT demonstrate", "Why"]]
    for d in M5["does_not_demonstrate"]:
        rows.append([d["item"], d["why"]])
    c.append(table(rows, [52 * mm, 118 * mm]))

    c.append(P("8. Portfolio honesty", "h1"))
    c.append(P("The target is Ghidra's decompile.exe: Apache-2.0 licensed, source public. Analysing it "
               "is permitted and reproducible by anyone with the same tool. This target demonstrates "
               "technique and reproducibility - not the commercial value of recovering a lost "
               "proprietary business application. For portfolio purposes it shows the method; client "
               "work always starts from a binary the client owns or is authorised to have analysed.", "body"))

    c.append(PageBreak())
    c.append(P("9. Method and limitations", "h1"))
    t = M5["timings"]
    c.append(P("<b>Engine:</b> {}; {}; {}.".format(M5["tooling"]["engine"], M5["tooling"]["analyzers"],
                                                   M5["tooling"]["loader"]), "body"))
    c.append(table([
        ["Stage", "Time"],
        ["Cold import", t["cold_import"]],
        ["Warm overview", "{} ms".format(t["warm_overview_ms"])],
        ["Warm per-function decompile", t["warm_per_function_decompile_s"]],
    ], [70 * mm, 100 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Evidence binding: every finding keyed to SHA-256 {}.".format(i5["sha256"]), "body"))
    c.append(P("Limitations - stated honestly:", "h2"))
    c += bullets(M5["limitations"])

    c.append(P("10. Evidence appendix", "h1"))
    c.append(P("Raw evidence files (deep-dive/evidence/05-decompile-exe/):", "body"))
    c.append(table([
        ["File", "Contents"],
        ["manifest.json", "Identity, counts, timings, tool list, provenance rules"],
        ["pseudocode-FUN_140001000.json (+0c0, +180)", "Unmodified decompiler output for each cited function, with annotations"],
        ["analysis-log.md", "Method, measurements, audit revision and limitations"],
    ], [70 * mm, 100 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P("Demonstration document. Produced with REA + Ghidra 12.2 on the analyst's own machine.", "small"))
    return c


# ------------------------------------------------------------------ build

build(
    os.path.join(DD, "craft-anything-cli-reconnaissance-brief.pdf"),
    kicker="Annotated Static Analysis Demonstration",
    title_lines=["Reconnaissance Brief", "craft-anything-cli.exe"],
    subtitle="Sample - binary triage and feasibility assessment",
    subject_rows=[
        ("FILE", M1["identity"]["file_name"]),
        ("SHA-256", "<font face='Courier' size='7'>" + M1["identity"]["sha256"] + "</font>"),
        ("SIZE", "{:,} bytes".format(M1["identity"]["size_bytes"])),
        ("FORMAT", M1["identity"]["container"] + " / " + M1["identity"]["architecture"]),
        ("DATE", M1["date"] + " (revised " + M1["revised"] + ")"),
    ],
    label="Reconnaissance Brief",
    content=craft_content,
)

build(
    os.path.join(DD, "decompile-exe-annotated-static-analysis.pdf"),
    kicker="Annotated Static Analysis Demonstration",
    title_lines=["Three MSVC Initializer", "Functions"],
    subtitle="Sample - decompile.exe, native x86-64 PE, C++ / MSVC",
    subject_rows=[
        ("FILE", "decompile.exe"),
        ("SHA-256", "<font face='Courier' size='7'>" + M5["identity"]["sha256"] + "</font>"),
        ("FORMAT", M5["identity"]["format"] + " / " + M5["identity"]["architecture"]),
        ("PROCEDURES", "{:,}".format(M5["identity"]["procedures"])),
        ("DATE", M5["date"] + " (revised " + M5["revised"] + ")"),
    ],
    label="Three MSVC Initializer Functions",
    content=decompile_content,
)

print("WROTE", os.path.join(DD, "craft-anything-cli-reconnaissance-brief.pdf"))
print("WROTE", os.path.join(DD, "decompile-exe-annotated-static-analysis.pdf"))
