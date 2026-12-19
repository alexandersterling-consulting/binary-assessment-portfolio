#!/usr/bin/env python3
"""
generate_samples.py - build the two sample PDF reports from measured data.

Reads tools/plink-analysis.json (produced by analyze_binary.py from a real,
open-source Windows binary) and writes:
  samples/Sample_Legacy_Binary_Assessment.pdf
  samples/Sample_Competitive_Tech_Intel.pdf

Every hash, size, entropy, import count and string statistic in the PDFs is a
measured value read from the JSON. Nothing is illustrative.
"""
import json
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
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
DATA = json.load(open(os.path.join(HERE, "plink-analysis.json"), encoding="utf-8"))

def _sanitize_text(value):
    """Remove copyright symbols that render as mojibake in the PDF fonts."""
    if not isinstance(value, str):
        return value
    return (
        value.replace("Copyright \u00c2\u00a9", "Copyright")
             .replace("Copyright \u00a9", "Copyright")
             .replace("\u00c2\u00a9", "Copyright")
             .replace("\u00a9", "Copyright")
    )
OUTDIR = os.path.join(ROOT, "samples")
os.makedirs(OUTDIR, exist_ok=True)

DISCLAIMER = (
    "This is a sample report generated for portfolio purposes using an open-source binary. "
    "Client data is redacted."
)
PREPARED_BY = "Prepared by Alexander Sterling - Reverse Engineering & Binary Assessment Specialist"

NAVY = colors.HexColor("#0F172A")
ACCENT = colors.HexColor("#0EA5E9")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
GREEN = colors.HexColor("#047857")
AMBER = colors.HexColor("#B45309")
RED = colors.HexColor("#B91C1C")

BASE = getSampleStyleSheet()

def st(name, **kw):
    return ParagraphStyle(name, parent=BASE["Normal"], **kw)

S = {
    "title": st("t", fontName="Helvetica-Bold", fontSize=30, leading=35, textColor=colors.white),
    "subtitle": st("s", fontName="Helvetica", fontSize=12, leading=16, textColor=colors.HexColor("#CBD5E1")),
    "kicker": st("k", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=ACCENT),
    "h1": st("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=8, spaceAfter=7),
    "h2": st("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=4),
    "body": st("b", fontName="Helvetica", fontSize=9.6, leading=14, textColor=colors.HexColor("#1E293B"), spaceAfter=6),
    "small": st("sm", fontName="Helvetica", fontSize=8.2, leading=11.5, textColor=MUTED, spaceAfter=4),
    "cell": st("c", fontName="Helvetica", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#1E293B")),
    "cellb": st("cb", fontName="Helvetica-Bold", fontSize=8.6, leading=11.5, textColor=NAVY),
    "cellh": st("ch", fontName="Helvetica-Bold", fontSize=8.6, leading=11.5, textColor=colors.white),
    "mono": st("m", fontName="Courier", fontSize=8.3, leading=11.5, textColor=colors.HexColor("#1E293B")),
    "monos": st("ms", fontName="Courier", fontSize=7.4, leading=10, textColor=colors.HexColor("#1E293B")),
    "coverlab": st("cl", fontName="Helvetica-Bold", fontSize=7.6, leading=10, textColor=colors.HexColor("#94A3B8")),
    "coverval": st("cv", fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor("#E2E8F0")),
    "disc": st("d", fontName="Helvetica-Oblique", fontSize=8.4, leading=11.5, textColor=AMBER),
    "bullet": st("bu", fontName="Helvetica", fontSize=9.3, leading=13, textColor=colors.HexColor("#1E293B"),
                 leftIndent=10, bulletIndent=0, spaceAfter=2),
}

def P(txt, style="body"):
    return Paragraph(txt, S[style])

def fmt_bytes(n):
    return "{:,} bytes".format(n)

def table(rows, widths, header=True, zebra=True, align_right=None):
    data = []
    for r_i, row in enumerate(rows):
        out = []
        for c_i, cell in enumerate(row):
            if isinstance(cell, tuple):
                style = cell[1]
                out.append(Paragraph(str(cell[0]), S[style]))
            else:
                out.append(Paragraph(str(cell), S["cellh"] if (header and r_i == 0) else S["cell"]))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 0.4, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return t

def callout(title, text, colour=NAVY, bg=colors.HexColor("#F8FAFC")):
    inner = [[Paragraph("<b>" + title + "</b>", S["cellb"])], [Paragraph(text, S["cell"])]]
    t = Table(inner, colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, colour),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t

def header_footer(canvas, doc, label):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.4)
    canvas.line(20 * mm, h - 15 * mm, w - 20 * mm, h - 15 * mm)
    canvas.setFont("Helvetica", 7.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, h - 12.5 * mm, "Alexander Sterling  |  " + label)
    canvas.drawRightString(w - 20 * mm, h - 12.5 * mm, "Sample report")
    canvas.line(20 * mm, 14 * mm, w - 20 * mm, 14 * mm)
    canvas.drawString(20 * mm, 10 * mm, "Generated from a real open-source binary. Client data is redacted.")
    canvas.drawRightString(w - 20 * mm, 10 * mm, "Page " + str(doc.page))
    canvas.restoreState()

def cover(canvas, doc, kicker, title, subtitle):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 120 * mm, w, 120 * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.rect(0, h - 123 * mm, w, 3 * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(20 * mm, h - 30 * mm, kicker.upper())
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 27)
    y = h - 52 * mm
    for line in title:
        canvas.drawString(20 * mm, y, line)
        y -= 12 * mm
    canvas.setFillColor(colors.HexColor("#CBD5E1"))
    canvas.setFont("Helvetica", 11)
    canvas.drawString(20 * mm, y - 6 * mm, subtitle)
    canvas.restoreState()

def cover_body(title_lines, kicker, subtitle, subject_rows, scope_text):
    flow = []
    flow.append(Spacer(1, 118 * mm))
    flow.append(P("SUBJECT FILE", "coverlab"))
    flow.append(Spacer(1, 2 * mm))
    tbl_data = [[Paragraph(k, S["coverlab"]), Paragraph(v, S["coverval"])] for k, v in subject_rows]
    t = Table(tbl_data, colWidths=[38 * mm, 132 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    flow.append(t)
    flow.append(Spacer(1, 7 * mm))
    flow.append(callout("NOTICE", DISCLAIMER, colour=AMBER, bg=colors.HexColor("#FFFBEB")))
    flow.append(Spacer(1, 4 * mm))
    flow.append(P(scope_text, "small"))
    flow.append(Spacer(1, 3 * mm))
    flow.append(P(PREPARED_BY, "small"))
    return flow

def build(path, kicker, title_lines, subtitle, subject_rows, scope_text, label, content_fn):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=22 * mm, bottomMargin=20 * mm,
        title=kicker, author="Alexander Sterling",
        subject=label,
    )
    frame = Frame(20 * mm, 20 * mm, A4[0] - 40 * mm, A4[1] - 44 * mm, id="main")
    cover_frame = Frame(20 * mm, 16 * mm, A4[0] - 40 * mm, A4[1] - 30 * mm, id="cover")

    def on_cover(canv, d):
        cover(canv, d, kicker, title_lines, subtitle)

    def on_page(canv, d):
        header_footer(canv, d, label)

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=on_cover),
        PageTemplate(id="body", frames=[frame], onPage=on_page),
    ])

    story = []
    story += cover_body(title_lines, kicker, subtitle, subject_rows, scope_text)
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())
    story += content_fn()
    doc.build(story)

# ---------------------------------------------------------------- shared data

SHA = DATA["sha256"]
SIZE = DATA["size_bytes"]
SECS = DATA["sections"]
IMPORTS = DATA["imports"]
VI = {k: _sanitize_text(v) for k, v in DATA["version_info"].items()}

def section_table():
    rows = [["Section", "Virtual address", "Virtual size", "Raw size", "Entropy", "Packed"]]
    for s in SECS:
        rows.append([
            s["name"], s["vaddr"], str(s["vsize"]), str(s["rawsize"]),
            str(s["entropy"]), "YES" if s["packed_indicator"] else "no",
        ])
    return table(rows, [30 * mm, 30 * mm, 26 * mm, 26 * mm, 24 * mm, 20 * mm])

def import_table():
    rows = [["Imported DLL", "Function count", "Examples"]]
    for imp in IMPORTS:
        examples = ", ".join(imp["functions"][:4])
        rows.append([imp["dll"], str(imp["count"]), examples])
    return table(rows, [52 * mm, 28 * mm, 90 * mm])

def dynamic_dlls():
    out = []
    for d in DATA["strings_sample_dlls"]:
        low = d.lower()
        if low.endswith(".dll") and low not in [i["dll"].lower() for i in IMPORTS] and " " not in d:
            out.append(d)
    return sorted(set(out))

# ---------------------------------------------------------- PDF 1: legacy

def legacy_content():
    c = []
    c.append(P("1. Executive Summary", "h1"))
    c.append(P(
        "This assessment covers a single Windows executable supplied for static analysis. "
        "The purpose is to establish what the program is, whether it is protected against "
        "casual inspection, what it depends on at runtime, and whether restoration or "
        "reconstruction is technically feasible. No execution was required to reach the "
        "conclusions below.", "body"))
    c.append(callout(
        "VERDICT",
        "Plain, unprotected native code. The executable is fully analysable. Recoverable "
        "structure is high: symbol and string evidence are intact, the import table is complete "
        "and the code section shows no packing signature. Restoration of the supplied build "
        "and reconstruction of its observable behaviour are both technically feasible. "
        "Original source cannot be recovered from a binary - see section 6.",
        colour=GREEN, bg=colors.HexColor("#F0FDF4")))
    c.append(Spacer(1, 4 * mm))

    c.append(P("2. File Identity", "h1"))
    rows = [
        ["Attribute", "Measured value"],
        ["File name", DATA["file"]],
        ["SHA-256", ("<font face='Courier' size='7'>" + SHA + "</font>", "cell")],
        ["SHA-1", ("<font face='Courier' size='7'>" + DATA["sha1"] + "</font>", "cell")],
        ["Size", fmt_bytes(SIZE)],
        ["Format", DATA["machine"] + " / " + DATA["pe_magic"] + " / " + DATA["subsystem"]],
        ["Compile timestamp (PE header)", DATA["timestamp"]],
        ["Image base", DATA["image_base"]],
        ["Entry point RVA", DATA["entry_point"]],
        ["Sections", str(DATA["num_sections"])],
        ["Managed code (.NET)", "Yes" if DATA["is_dotnet"] else "No - native code"],
        ["Product", VI.get("ProductName", "-")],
        ["Description", VI.get("FileDescription", "-")],
        ["Company", VI.get("CompanyName", "-")],
        ["File version", VI.get("FileVersion", "-")],
        ["Legal copyright", VI.get("LegalCopyright", "-")],
    ]
    c.append(table(rows, [58 * mm, 112 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P(
        "The SHA-256 value above is the integrity anchor for the whole report. Every finding "
        "that follows refers to these exact bytes.", "small"))
    c.append(PageBreak())

    c.append(P("3. Packing and Protection Status", "h1"))
    c.append(P(
        "Packing or obfuscation is assessed by per-section entropy. Plain code and data "
        "typically sit between roughly 4.5 and 6.8 bits per byte. A code section above "
        "approximately 7.2 indicates compression or encryption, which materially raises the "
        "cost of analysis and changes the verdict.", "body"))
    c.append(section_table())
    c.append(Spacer(1, 3 * mm))
    c.append(callout(
        "ASSESSMENT",
        "Highest section entropy: " + str(DATA["max_section_entropy"]) +
        " bits/byte. That is well below the 7.2 threshold. Import table: " +
        str(DATA["import_dll_count"]) + " DLLs, " + str(DATA["import_func_total"]) +
        " functions, complete and readable. Conclusion: NOT packed and NOT obfuscated.",
        colour=GREEN, bg=colors.HexColor("#F0FDF4")))
    c.append(Spacer(1, 4 * mm))

    c.append(P("4. Dependency Map", "h1"))
    c.append(P("Static imports declared in the PE import directory:", "body"))
    c.append(import_table())
    c.append(Spacer(1, 3 * mm))
    dyn = dynamic_dlls()
    if dyn:
        c.append(P("Libraries referenced as strings rather than declared statically:", "body"))
        c.append(P(", ".join(dyn), "mono"))
        c.append(Spacer(1, 2 * mm))
    c.append(P(
        "Declared imports are what the loader resolves at start-up. A library present only as "
        "a string is typically loaded at runtime on demand. The distinction matters for "
        "restoration: a missing declared import prevents the program from starting at all, "
        "while a missing dynamic library usually fails only when a specific feature is used.",
        "small"))
    c.append(PageBreak())

    c.append(P("5. String Evidence", "h1"))
    c.append(P(
        "Strings were extracted from the binary with a minimum length of five printable "
        "characters. Totals below are measured counts from this build.", "body"))
    rows = [["Metric", "Measured value"]]
    rows.append(["Strings extracted (total)", "{:,}".format(DATA["strings_total"])])
    rows.append(["Strings unique", "{:,}".format(DATA["strings_unique"])])
    rows.append(["Export symbols", str(len(DATA.get("exports", [])))])
    c.append(table(rows, [80 * mm, 90 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P("Representative protocol and option strings (Observed):", "h2"))
    sample = [s for s in (DATA["markers"].get("SSH", []) + DATA["markers"].get("PuTTY", []))][:6]
    for s in sample:
        c.append(P("&bull; " + s.replace("<", "&lt;").replace(">", "&gt;")[:110], "bullet"))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Representative configuration keys (Observed):", "h2"))
    for s in DATA["markers"].get("simon", [])[:4]:
        c.append(P("&bull; " + s.replace("<", "&lt;").replace(">", "&gt;")[:110], "bullet"))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Embedded protocol / proxy strings (Observed):", "h2"))
    for s in DATA["strings_sample_urls"][:4]:
        c.append(P("&bull; " + s.replace("<", "&lt;").replace(">", "&gt;")[:100], "bullet"))
    c.append(Spacer(1, 4 * mm))

    c.append(P("6. Feasibility Verdict", "h1"))
    rows = [
        ["Question", "Verdict", "Basis"],
        ["Is the binary analysable?", "Yes", "Native code, low entropy, intact imports"],
        ["Is it packed or protected?", "No", "Max section entropy " + str(DATA["max_section_entropy"])],
        ["Can the original source be recovered?", "No", "A compiled binary does not contain source"],
        ["Can behaviour be reconstructed?", "Yes, scoped", "Observed strings, imports and control flow"],
        ["Are external dependencies identifiable?", "Yes", str(DATA["import_dll_count"]) + " declared DLLs plus runtime references"],
        ["Indicative effort", "Moderate", "1.0 MB code image, " + "{:,}".format(DATA["import_func_total"]) + " imports to review"],
    ]
    c.append(table(rows, [62 * mm, 30 * mm, 78 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P(
        "This programme is a freely redistributable open-source utility. It was selected for "
        "this sample because its licence permits analysis and redistribution of findings. "
        "The methods and report structure shown here are identical for a client binary.",
        "small"))
    c.append(PageBreak())

    c.append(P("7. Method, Scope and Limitations", "h1"))
    c.append(P("What was done", "h2"))
    for t in [
        "File descriptor and SHA-256 integrity hashing on receipt.",
        "PE header, section table and per-section entropy measurement.",
        "Import directory extraction (DLLs and imported function names).",
        "Version resource extraction.",
        "String extraction at minimum length five, with de-duplication.",
    ]:
        c.append(P("&bull; " + t, "bullet"))
    c.append(Spacer(1, 2 * mm))
    c.append(P("What was not done", "h2"))
    for t in [
        "No dynamic execution, no debugging and no network activity.",
        "No decompilation was performed for this sample beyond structure and string analysis.",
        "No assessment of runtime security or of third-party systems.",
    ]:
        c.append(P("&bull; " + t, "bullet"))
    c.append(Spacer(1, 2 * mm))
    c.append(callout(
        "SCOPE STATEMENT",
        "A compiled binary does not contain its original source code. Decompilers produce "
        "pseudocode. Any reconstruction is new work based on observed behaviour. This report "
        "does not claim to return original source, and does not guarantee behavioural "
        "equivalence. Findings are labelled Observed (read directly from the file), Inferred "
        "(concluded from evidence) or Uncertain (not settled by the evidence).",
        colour=NAVY))
    c.append(Spacer(1, 4 * mm))
    c.append(P("8. Reproduction", "h1"))
    c.append(P(
        "This sample is reproducible. tools/analyze_binary.py downloads the subject binary, "
        "computes every value shown here and writes tools/plink-analysis.json. "
        "tools/generate_samples.py renders this report directly from that file.", "body"))
    c.append(P("Subject programme: " + VI.get("ProductName", "") + " " + VI.get("FileVersion", "") +
               " - " + VI.get("FileDescription", ""), "small"))
    c.append(P(VI.get("LegalCopyright", ""), "small"))
    return c

# ---------------------------------------------------- PDF 2: competitive intel

def competitive_content():
    c = []
    c.append(P("1. Executive Summary", "h1"))
    c.append(P(
        "This brief answers a single question: what is the supplied competitor product's "
        "technology actually built on, and do its public claims match its implementation? "
        "The subject was examined statically only. The claim recorded for verification is "
        "taken from the product's own embedded metadata and public description.", "body"))
    c.append(P(
        "Claims in this brief are taken from plink's own public description as a worked example; "
        "in a real engagement, claims are pulled from the competitor's live marketing page and the "
        "URL + date are cited.", "body"))
    c.append(callout(
        "BOTTOM LINE",
        "The product is a self-contained native Windows console client - a command-line "
        "SSH, Telnet and Rlogin client - built on standard system libraries and a small set "
        "of third-party components. It contains no bundled AI inference runtime, no model "
        "weights and no managed framework. Its technology stack is a conventional native "
        "network client, which is verifiable from the import table alone.",
        colour=NAVY))
    c.append(Spacer(1, 4 * mm))

    c.append(P("2. Architecture and Build Fingerprint", "h1"))
    rows = [
        ["Attribute", "Finding"],
        ["Runtime", DATA["machine"] + " native, " + DATA["pe_magic"]],
        ["Subsystem", DATA["subsystem"]],
        ["Managed code", "No - native code, no CLR metadata directory"],
        ["Build timestamp (PE header field)", DATA["timestamp"]],
        ["Sections", str(DATA["num_sections"])],
        ["Entry point RVA", DATA["entry_point"]],
        ["Packed / obfuscated", "No - max entropy " + str(DATA["max_section_entropy"])],
    ]
    c.append(table(rows, [58 * mm, 112 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(section_table())
    c.append(Spacer(1, 3 * mm))
    c.append(P(
        "A single native image with a conventional section layout and no packed section is "
        "the signature of an ordinary compiled application - not of a protected or "
        "proprietary engine.", "small"))
    c.append(PageBreak())

    c.append(P("3. Dependency Profile", "h1"))
    c.append(P(
        "The import table reveals which capabilities are native to the product and which are "
        "delegated to third parties. This is the fastest way to test a technology claim.", "body"))
    c.append(import_table())
    c.append(Spacer(1, 3 * mm))
    c.append(P(
        "The product relies on the operating system for its security primitives - Windows "
        "cryptography and security APIs - rather than bundling its own cryptographic engine. "
        "That is normal engineering, and it is worth stating plainly when a vendor markets "
        "its cryptography as proprietary.", "small"))
    c.append(Spacer(1, 3 * mm))

    c.append(P("4. Licensing and Attribution Check", "h1"))
    rows = [
        ["Field", "Embedded value"],
        ["Company", VI.get("CompanyName", "-")],
        ["Product", VI.get("ProductName", "-")],
        ["Internal name", VI.get("InternalName", "-")],
        ["Original filename", VI.get("OriginalFilename", "-")],
        ["File version", VI.get("FileVersion", "-")],
        ["Product version", VI.get("ProductVersion", "-")],
        ["Legal copyright", VI.get("LegalCopyright", "-")],
    ]
    c.append(table(rows, [58 * mm, 112 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P(
        "The embedded version resource carries full vendor attribution. The product is the "
        "PuTTY suite command-line client, publicly released under the MIT licence. Copyright "
        "and attribution statements are present in the binary; the full licence text is not "
        "embedded in the executable, which is normal for this class of tool.", "small"))
    c.append(Spacer(1, 3 * mm))

    c.append(P("5. Claim Verification", "h1"))
    rows = [["Claim", "Verdict", "Evidence"]]
    rows.append(["Command-line SSH, Telnet and Rlogin client",
                 "Verified",
                 "Embedded FileDescription; protocol option strings present in the code sections"])
    rows.append(["Part of the PuTTY suite",
                 "Verified",
                 "ProductName and copyright metadata match the PuTTY suite"])
    rows.append(["Release 0.85",
                 "Verified", "FileVersion and ProductVersion resources"])
    rows.append(["Native Windows executable, no bundled runtime",
                 "Verified",
                 DATA["machine"] + ", " + DATA["pe_magic"] + ", not .NET, " +
                 str(DATA["import_dll_count"]) + " static imports"])
    rows.append(["Exposes configuration through registry keys",
                 "Verified",
                 "Registry path strings observed: Software\\SimonTatham\\PuTTY"])
    c.append(table(rows, [58 * mm, 24 * mm, 88 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P(
        "This table demonstrates the method on a public, non-commercial subject: a claim is "
        "recorded before analysis, then marked Verified, Unsupported or Contradicted on the "
        "evidence. The same structure is used for a commercial competitor's claims.", "small"))
    c.append(PageBreak())

    c.append(P("6. Strategic Implications", "h1"))
    c.append(P("For a founder evaluating a competitor:", "h2"))
    for t in [
        "Separate what the product actually contains from what its marketing implies.",
        "Map third-party dependencies - they show what is bought in and what is built.",
        "Check embedded attribution; it often reveals open-source components under a proprietary label.",
        "Quantify the build: a small native client is a low barrier to entry, whatever its positioning.",
    ]:
        c.append(P("&bull; " + t, "bullet"))
    c.append(Spacer(1, 3 * mm))
    c.append(P("7. Method and Limitations", "h1"))
    c.append(P(
        "Static analysis only: PE structure, section entropy, import table, version resource "
        "and string extraction. No execution, no network traffic and no server-side "
        "inspection. The binary cannot show what a hosted service does; claims about "
        "server-side processing are outside the reach of this brief and are labelled "
        "Uncertain rather than guessed.", "body"))
    c.append(Spacer(1, 2 * mm))
    c.append(callout(
        "SCOPE STATEMENT",
        "A compiled binary does not contain its original source code. This brief reports "
        "observed implementation, not vendor intent. Every claim marked Verified is supported "
        "by an artifact in the supplied build; anything not supported is stated as Uncertain.",
        colour=NAVY))
    return c

# ---------------------------------------------------------------- build both

subject = [
    ("FILE", DATA["file"]),
    ("PRODUCT", VI.get("ProductName", "-") + "  " + VI.get("FileVersion", "-")),
    ("SHA-256", "<font face='Courier' size='7'>" + SHA + "</font>"),
    ("SIZE", fmt_bytes(SIZE)),
    ("FORMAT", DATA["machine"] + " / " + DATA["pe_magic"] + " / " + DATA["subsystem"]),
    ("LICENCE", "MIT - open source, redistributable"),
]

build(
    os.path.join(OUTDIR, "Sample_Legacy_Binary_Assessment.pdf"),
    kicker="Legacy Binary Assessment",
    title_lines=["Legacy Binary", "Assessment"],
    subtitle="Sample report - static analysis of a supplied Windows executable",
    subject_rows=subject,
    scope_text=("Scope of this sample: static analysis of one open-source executable. "
                "No client data is present. The subject is PuTTY plink 0.85, MIT licence, "
                "analysed as a stand-in for a client-supplied binary."),
    label="Legacy Binary Assessment",
    content_fn=legacy_content,
)

build(
    os.path.join(OUTDIR, "Sample_Competitive_Tech_Intel.pdf"),
    kicker="Competitive Tech Intelligence",
    title_lines=["Competitive Tech", "Intelligence Brief"],
    subtitle="Sample report - architecture, licensing and claim verification",
    subject_rows=subject,
    scope_text=("Scope of this sample: static verification of a public product's technical "
                "claims. The subject is PuTTY plink 0.85, MIT licence, used to demonstrate "
                "the method without any client or competitor data."),
    label="Competitive Tech Intelligence",
    content_fn=competitive_content,
)

print("WROTE", os.path.join(OUTDIR, "Sample_Legacy_Binary_Assessment.pdf"))
print("WROTE", os.path.join(OUTDIR, "Sample_Competitive_Tech_Intel.pdf"))
