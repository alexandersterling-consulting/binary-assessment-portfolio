#!/usr/bin/env python3
"""
update_readme.py - idempotent update of the root README.md.

1. Replaces the [ADD EMAIL] placeholder with the professional address.
2. Replaces the [ADD SCHEDULING LINK] placeholder with the booking note.
3. Ensures the "### Deep-Dive Demonstrations" subsection exists under
   "## Sample Deliverables", linking the two deep-dive PDFs and the evidence
   bundle, with one sentence for each demonstration.

Safe to run repeatedly: substitutions are skipped when already applied.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
README = os.path.join(ROOT, "README.md")

EMAIL = "alexandersterling.consulting@proton.me"
BOOKING = "DM me on LinkedIn"

BLOCK = """### Deep-Dive Demonstrations

Two further reports go beyond the format samples above and show the analysis pipeline at depth. Each ships with its own evidence bundle.

| Report | Subject | Focus |
|---|---|---|
| [Annotated Static Analysis Demonstration - craft-anything-cli.exe](deep-dive/craft-anything-cli-reconnaissance-brief.pdf) | 38 MB Rust PE, 7 sections, 16 imported modules, 235 functions | Capability profiling by import group. The craft-anything demo proves Rust capability profiling by import group. |
| [Annotated Static Analysis Demonstration - decompile.exe](deep-dive/decompile-exe-annotated-static-analysis.pdf) | Ghidra 12.2 decompile.exe, 6,477 procedures, 2,773 strings | Three MSVC initializer functions with raw decompiler pseudocode. The decompile.exe demo proves real Ghidra decompilation and MSVC std::string layout identification. |

[Evidence bundle](deep-dive/evidence/) - manifests, PE parse, per-function pseudocode and analysis logs for both demonstrations.

"""


def main():
    text = open(README, encoding="utf-8").read()
    changed = False

    if "[ADD EMAIL]" in text:
        text = text.replace("[ADD EMAIL]", EMAIL)
        changed = True
    if "[ADD SCHEDULING LINK]" in text:
        text = text.replace("[ADD SCHEDULING LINK]", BOOKING)
        changed = True

    if "### Deep-Dive Demonstrations" not in text:
        anchor = "## Tech Stack"
        if anchor not in text:
            raise SystemExit("anchor not found: " + anchor)
        text = text.replace(anchor, BLOCK + anchor, 1)
        changed = True

    if changed:
        open(README, "w", encoding="utf-8", newline="\n").write(text)
        print("README.md updated")
    else:
        print("README.md already up to date")

    # report resulting contact rows
    for line in text.splitlines():
        if "| Email |" in line or "| Booking |" in line:
            print("  " + line.strip())
    print("  deep-dive section present:", "### Deep-Dive Demonstrations" in text)


if __name__ == "__main__":
    main()
