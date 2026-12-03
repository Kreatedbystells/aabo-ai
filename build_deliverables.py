#!/usr/bin/env python3
"""Regenerate every supervisor-facing file from the currently built document.

The document is generated, so after a rebuild the glanceable copies beside it go stale. This
produces, from one source of truth (the built .docx):

  Amarachi_Stella_Awazie_Project_Full.docx / .pdf               the whole project
  Amarachi_Stella_Awazie_Title_Page.docx / .pdf                 page 1, folio i
  Amarachi_Stella_Awazie_Certification_Page.docx / .pdf         page 3, folio iii

The two single pages are the *actual* pages of the built document — the Word extracts come from
extract_pages_docx.py, which moves the paragraphs out rather than retyping them, and the PDFs are
sliced out of the rendered full PDF. Nothing is re-typed, so the copies cannot disagree with the
document they came from.

Run with the project interpreter, from the project directory:
    ml/bin/python build_deliverables.py
"""
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/Users/amarachi/Downloads"
SRC = f"{OUT}/Amarachi_Stella_Awazie_Final_Year_Project_Draft.docx"
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
PY = os.path.join(HERE, "ml", "bin", "python")

TITLE_LINE = "AI-POWERED PHISHING DETECTION AND URL CLASSIFICATION TOOL"
CERT_MARK = "CERTIFICATION"
MATRIC = "NOU241741241"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:12]


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r


def main():
    if not os.path.exists(SRC):
        sys.exit(f"missing source document: {SRC}")

    # 1. the Word extracts (full copy, title page, certification page)
    print("extracting the single pages as Word files ...")
    run([PY, os.path.join(HERE, "extract_pages_docx.py")])

    full_docx = f"{OUT}/Amarachi_Stella_Awazie_Project_Full.docx"
    if md5(full_docx) != md5(SRC):
        sys.exit("the full .docx copy is not identical to the source document")

    # 2. render the full document, then slice pages 1 and 3 out of the render
    print("rendering the document with LibreOffice ...")
    scratch = os.path.expanduser("~/.hermes/cache/scratch")
    os.makedirs(scratch, exist_ok=True)
    run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", scratch, SRC])

    from pypdf import PdfReader, PdfWriter
    rendered = os.path.join(scratch, os.path.basename(SRC).replace(".docx", ".pdf"))
    reader = PdfReader(rendered)
    pages = len(reader.pages)
    print(f"rendered: {pages} pages")

    full_pdf = f"{OUT}/Amarachi_Stella_Awazie_Project_Full.pdf"
    shutil.copyfile(rendered, full_pdf)

    def first_page_text(i):
        return " ".join((reader.pages[i].extract_text() or "").split())

    def only_page(src_index, dst_name):
        w = PdfWriter()
        w.add_page(reader.pages[src_index])
        p = f"{OUT}/{dst_name}"
        with open(p, "wb") as f:
            w.write(f)
        return p, first_page_text(src_index)

    title_pdf, title_txt = only_page(0, "Amarachi_Stella_Awazie_Title_Page.pdf")
    cert_pdf, cert_txt = only_page(2, "Amarachi_Stella_Awazie_Certification_Page.pdf")

    # 3. the slices must be the pages they claim to be
    checks = [
        ("page 1 is the title page", TITLE_LINE in title_txt and MATRIC in title_txt),
        ("page 3 is the certification page", CERT_MARK in cert_txt and MATRIC in cert_txt),
        ("full PDF is the whole document", pages > 100),
        ("full .docx is byte-identical to the source", md5(full_docx) == md5(SRC)),
    ]
    print()
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")

    print()
    for p in (full_docx, f"{OUT}/Amarachi_Stella_Awazie_Title_Page.docx",
              f"{OUT}/Amarachi_Stella_Awazie_Certification_Page.docx",
              full_pdf, title_pdf, cert_pdf):
        size = os.path.getsize(p)
        extra = ""
        if p.endswith(".pdf"):
            extra = f"  {len(PdfReader(p).pages)} page(s)"
        print(f"  {os.path.basename(p):58s} {size:>12,} B  md5 {md5(p)}{extra}")

    if not all(ok for _, ok in checks):
        sys.exit("one or more checks failed")


if __name__ == "__main__":
    main()
