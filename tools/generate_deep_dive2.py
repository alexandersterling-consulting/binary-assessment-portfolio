#!/usr/bin/env python3
"""
generate_deep_dive2.py - render deep-dive/real-logic-analysis.pdf from the
Ghidra 12.2 headless evidence file.

Reads:  deep-dive/evidence/06-real-logic/real-logic-analysis.json
Writes: deep-dive/real-logic-analysis.pdf

Every figure comes from that JSON. Nothing is hard-coded except report wording.
"""
import json
import os
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DD = os.path.join(ROOT, "deep-dive")
SRC = os.path.join(DD, "evidence", "06-real-logic", "real-logic-analysis.json")
OUT = os.path.join(DD, "real-logic-analysis.pdf")

D = json.load(open(SRC, encoding="utf-8"))
RL = D["real_logic"]
PROV = D["provenance"]

ANALYST = "Alexander Sterling"
DISCLAIMER = ("Self-directed demonstration. No client data. "
              "Target is open-source / analyst-owned.")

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
    "h1": st("h1", fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=NAVY, spaceBefore=8, spaceAfter=6),
    "h2": st("h2", fontName="Helvetica-Bold", fontSize=10.2, leading=13.5, textColor=NAVY, spaceBefore=7, spaceAfter=3),
    "body": st("b", fontName="Helvetica", fontSize=9.4, leading=13.2, textColor=colors.HexColor("#1E293B"), spaceAfter=5),
    "small": st("sm", fontName="Helvetica", fontSize=8.1, leading=11, textColor=MUTED, spaceAfter=4),
    "cell": st("c", fontName="Helvetica", fontSize=8.3, leading=10.8, textColor=colors.HexColor("#1E293B")),
    "cellh": st("ch", fontName="Helvetica-Bold", fontSize=8.3, leading=10.8, textColor=colors.white),
    "mono": st("m", fontName="Courier", fontSize=7.6, leading=9.8, textColor=colors.HexColor("#1E293B")),
    "code": st("cd", fontName="Courier", fontSize=6.6, leading=8.2, textColor=colors.HexColor("#E2E8F0")),
    "coverlab": st("cl", fontName="Helvetica-Bold", fontSize=7.3, leading=9.5, textColor=colors.HexColor("#94A3B8")),
    "coverval": st("cv", fontName="Helvetica", fontSize=8.6, leading=11.4, textColor=colors.HexColor("#E2E8F0")),
    "bullet": st("bu", fontName="Helvetica", fontSize=9.2, leading=12.6, textColor=colors.HexColor("#1E293B"),
                 leftIndent=9, spaceAfter=2),
}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(t, style="body"):
    return Paragraph(t, S[style])


def table(rows, widths, header=True):
    data = []
    for r_i, row in enumerate(rows):
        out = [Paragraph(esc(c), S["cellh"] if (header and r_i == 0) else S["cell"]) for c in row]
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
    ]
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
    ]))
    return t


def code_lines(text, style="code"):
    rows = [[Paragraph(esc(ln) if ln.strip() else "&nbsp;", S[style])] for ln in text.split("\n")]
    t = Table(rows, colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODEBG),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 0),
    ]))
    return t


def side_by_side(disasm, pseudocode):
    left = disasm.split("\n")
    right = pseudocode.split("\n")
    rows = [[Paragraph("DISASSEMBLY (address, bytes, instruction)", S["cellh"]),
             Paragraph("DECOMPILED PSEUDOCODE (Ghidra 12.2)", S["cellh"])]]
    n = max(len(left), len(right))
    for i in range(n):
        a = left[i] if i < len(left) else ""
        b = right[i] if i < len(right) else ""
        rows.append([Paragraph(esc(a) if a.strip() else "&nbsp;", S["mono"]),
                     Paragraph(esc(b) if b.strip() else "&nbsp;", S["mono"])])
    t = Table(rows, colWidths=[84 * mm, 86 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 1.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
        ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#F8FAFC")),
    ]))
    return t


def find_evidence(text, kind):
    """Return the first line, with its number, matching a structural feature."""
    lines = text.split("\n")
    patterns = {
        "loop": re.compile(r"\b(while|for)\s*\(|\bdo\s*\{"),
        "branch": re.compile(r"\b(if|switch)\s*\("),
        "deref": re.compile(r"->|\*\s*\("),
    }
    rx = patterns[kind]
    for i, ln in enumerate(lines, 1):
        if rx.search(ln):
            return i, ln.strip()
    return None, None


def cover(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 118 * mm, w, 118 * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.rect(0, h - 121 * mm, w, 3 * mm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.setFont("Helvetica-Bold", 8.2)
    canvas.drawString(20 * mm, h - 30 * mm, "REAL LOGIC ANALYSIS")
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 24)
    canvas.drawString(20 * mm, h - 52 * mm, "Loop, Branch and")
    canvas.drawString(20 * mm, h - 63 * mm, "Struct Access")
    canvas.setFillColor(colors.HexColor("#CBD5E1"))
    canvas.setFont("Helvetica", 10.5)
    canvas.drawString(20 * mm, h - 80 * mm, "Ghidra 12.2 headless decompilation of a real function")
    canvas.restoreState()


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.4)
    canvas.line(20 * mm, h - 15 * mm, w - 20 * mm, h - 15 * mm)
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, h - 12.6 * mm, ANALYST + "  |  Real Logic Analysis")
    canvas.drawRightString(w - 20 * mm, h - 12.6 * mm, "Self-directed demonstration")
    canvas.line(20 * mm, 14 * mm, w - 20 * mm, 14 * mm)
    canvas.drawString(20 * mm, 10 * mm, "No client data. Target is open-source.")
    canvas.drawRightString(w - 20 * mm, 10 * mm, "Page " + str(doc.page))
    canvas.restoreState()


def cover_flow():
    f = [Spacer(1, 118 * mm)]
    f.append(P("SUBJECT", "coverlab"))
    f.append(Spacer(1, 1.5 * mm))
    rows = [
        ("FILE", D["program_name"]),
        ("SHA-256", "<font face='Courier' size='7'>" + D["sha256"] + "</font>"),
        ("FUNCTION", RL["name"] + " at " + RL["entry"]),
        ("GHIDRA", PROV["ghidra_version"] + " (headless)"),
        ("ANALYSIS DATE", PROV["analysis_date"]),
    ]
    t = Table([[Paragraph(esc(k), S["coverlab"]), Paragraph(v, S["coverval"])] for k, v in rows],
              colWidths=[36 * mm, 134 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
    ]))
    f.append(t)
    f.append(Spacer(1, 6 * mm))
    f.append(callout("DISCLAIMER", DISCLAIMER, colour=AMBER, bg=colors.HexColor("#FFFBEB")))
    f.append(Spacer(1, 4 * mm))
    f.append(P("Prepared by: " + ANALYST, "small"))
    return f


def content():
    c = []
    c.append(P("1. Purpose and reproducibility", "h1"))
    c.append(P(
        "This report demonstrates function-level decompilation on a real, open-source "
        "Windows x64 binary. The target ships with Ghidra 12.2 under the Apache License 2.0, "
        "so any reader can repeat every step below.", "body"))
    rows = [
        ["Item", "Value"],
        ["Target", D["program_name"]],
        ["SHA-256", D["sha256"]],
        ["Download", PROV["download_url"]],
        ["File in distribution", PROV["source_path_in_distribution"]],
        ["Ghidra version", PROV["ghidra_version"]],
        ["Analysis date", PROV["analysis_date"]],
        ["Function count", "{:,}".format(D["function_count"])],
    ]
    c.append(table(rows, [46 * mm, 124 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Headless command line used for this analysis:", "h2"))
    c.append(code_lines(PROV["headless_command_line"]))
    c.append(Spacer(1, 2 * mm))
    c.append(P("Any reader with Ghidra 12.2 and this file can reproduce the decompilation and "
               "compare it byte-for-byte against the SHA-256 above.", "small"))

    c.append(P("2. Function selected", "h1"))
    c.append(P(
        "The function below was selected automatically from the analysed program by requiring "
        "all three of: a loop (a backward branch), a conditional branch, and a pointer or "
        "struct-field dereference. It is not a compiler-generated initializer or a thunk.", "body"))
    rows = [
        ["Property", "Value"],
        ["Name", RL["name"]],
        ["Entry address", RL["entry"]],
        ["Instructions", str(RL["instruction_count"])],
        ["Callers", ", ".join(RL.get("callers") or []) or "(none recorded)"],
        ["Callees", ", ".join(RL.get("callees") or []) or "(none recorded)"],
    ]
    c.append(table(rows, [46 * mm, 124 * mm]))

    c.append(PageBreak())
    c.append(P("3. Disassembly and pseudocode, side by side", "h1"))
    c.append(P(
        "Left: raw instruction bytes and mnemonics as Ghidra decoded them. Right: the "
        "decompiler's pseudocode. Rows are aligned for presentation only - a given instruction "
        "does not map one-to-one onto the adjacent pseudocode line, and that correspondence is "
        "UNCERTAIN.", "small"))
    c.append(Spacer(1, 2 * mm))
    c.append(side_by_side(RL["disassembly"], RL["decompiled_c"]))

    c.append(PageBreak())
    c.append(P("4. Structural annotations", "h1"))
    c.append(P(
        "Each feature is anchored to the first matching line of the decompiled output. The "
        "feature's presence is OBSERVED in the decompiler output; its interpretation is INFERRED.",
        "body"))
    rows = [["Feature", "Line", "Evidence", "Label"]]
    for label, kind, interp in [
        ("Loop", "loop", "a loop construct (while / for / do) appears in the decompiled output"),
        ("Conditional branch", "branch", "an if or switch construct appears in the decompiled output"),
        ("Pointer / struct access", "deref", "a pointer field access or pointer dereference appears"),
    ]:
        ln, text = find_evidence(RL["decompiled_c"], kind)
        rows.append([label, str(ln) if ln else "-", text or "-",
                     "OBSERVED (construct present) + INFERRED (interpretation)"])
    c.append(table(rows, [34 * mm, 14 * mm, 82 * mm, 40 * mm]))
    c.append(Spacer(1, 2 * mm))
    c.append(callout(
        "PROVENANCE RULE",
        "Every statement in this report is bound to function " + RL["name"] + " at " + RL["entry"] +
        " and to SHA-256 " + D["sha256"] + ". No finding from another function is merged into "
        "this description. Structure and variable names are the decompiler's, not the author's "
        "original source.", colour=NAVY))

    c.append(P("5. What this demonstrates, and what it does not", "h1"))
    rows = [
        ["Demonstrates", "Evidence"],
        ["Function-level decompilation with Ghidra 12.2 headless", str(RL["instruction_count"]) + " instructions decompiled at " + RL["entry"]],
        ["Recognition of loop, branch and pointer access in compiled code", "annotations in section 4"],
        ["Call-graph context", "callers: " + (", ".join(RL.get("callers") or []) or "none") + "; callees: " + (", ".join(RL.get("callees") or []) or "none")],
        ["Reproducibility", "target SHA-256 and download URL given in section 1"],
    ]
    c.append(table(rows, [62 * mm, 108 * mm]))
    c.append(Spacer(1, 2 * mm))
    rows = [
        ["Does not demonstrate", "Why"],
        ["Recovery of original source", "decompiler output is pseudocode, not the author's source"],
        ["Behavioural equivalence of a rebuild", "no rebuild was produced or tested"],
        ["Dynamic behaviour", "static analysis only; the binary was not executed"],
        ["Complete recovery of the program", "one function is analysed, not the whole binary"],
    ]
    c.append(table(rows, [62 * mm, 108 * mm]))

    c.append(P("6. Method and limitations", "h1"))
    c.append(P(
        "Ghidra 12.2 was run headless: the target was imported, analysed with the default "
        "analyzers, and decompiled with the built-in decompiler. The function was selected by "
        "the criteria in section 2 and decompiled once. Instruction bytes are shown exactly as "
        "decoded.", "body"))
    for t in [
        "Static analysis only; the binary was not executed.",
        "Variable and structure names are synthetic; the binary is stripped.",
        "Struct-layout interpretation is INFERRED from compiler conventions, not from symbols.",
        "One function is shown; conclusions are not extrapolated to the whole program.",
        "A compiled binary does not contain its original source code.",
    ]:
        c.append(P("&bull; " + t, "bullet"))

    c.append(P("7. Evidence files", "h1"))
    c.append(table([
        ["File", "Contents"],
        ["deep-dive/evidence/06-real-logic/real-logic-analysis.json", "Full raw output: identity, command line, function, disassembly, pseudocode, annotations"],
        ["tools/ghidra/DumpRealLogic.java", "The headless script used to produce that JSON"],
        ["tools/verify_evidence.py", "Re-derives hash, size, entropy, section and import counts from the target"],
    ], [72 * mm, 98 * mm]))
    c.append(Spacer(1, 3 * mm))
    c.append(P("Demonstration document. Produced with Ghidra 12.2 headless on the analyst's machine.", "small"))
    return c


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=22 * mm, bottomMargin=20 * mm,
                          title="Real Logic Analysis", author=ANALYST,
                          subject="Loop, branch and struct access decompilation")
    frame = Frame(20 * mm, 20 * mm, A4[0] - 40 * mm, A4[1] - 44 * mm, id="main")
    cover_frame = Frame(20 * mm, 16 * mm, A4[0] - 40 * mm, A4[1] - 30 * mm, id="cover")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=cover),
        PageTemplate(id="body", frames=[frame], onPage=footer),
    ])
    story = cover_flow()
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())
    story += content()
    doc.build(story)
    print("WROTE", OUT)


if __name__ == "__main__":
    build()
