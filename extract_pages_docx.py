#!/usr/bin/env python3
"""Extract the title page and the certification page from the built project as
standalone, editable Word documents, and copy the full project to a clean name.

The built document starts each page with <w:pageBreakBefore/> rather than a break
run, so pages are cut on that marker. The pages are moved element by element
rather than retyped, which preserves the fonts, bold runs, tab stops and the
dotted signature rules exactly. Each extract keeps the document's own styles, has
its page-break flag cleared (so it does not begin on page two of a one-page file),
has its footer pinned to the folio the page carries in the bound document, and has
the figure media belonging to the deleted chapters pruned out of the package.
"""
import copy
import shutil
import zipfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

SRC = "/Users/amarachi/Downloads/Amarachi_Stella_Awazie_Final_Year_Project_Draft.docx"
OUT = "/Users/amarachi/Downloads"
SECT = qn("w:sectPr")


def starts_page(p):
    """True if this paragraph carries <w:pageBreakBefore/>."""
    pPr = p.find(qn("w:pPr"))
    return pPr is not None and pPr.find(qn("w:pageBreakBefore")) is not None


def page_spans(doc):
    """Return [(start, end_exclusive)] element index ranges, one per page."""
    body = [el for el in doc.element.body if el.tag != SECT]
    starts = [i for i, el in enumerate(body) if el.tag == qn("w:p") and starts_page(el)]
    if not starts or starts[0] != 0:
        starts = [0] + starts
    spans = [(starts[i], starts[i + 1]) for i in range(len(starts) - 1)]
    spans.append((starts[-1], len(body)))
    return body, spans


def clean(p):
    """Drop the page-break flags and rendering hints from a kept element."""
    for br in list(p.iter(qn("w:br"))):
        if br.get(qn("w:type")) == "page":
            br.getparent().remove(br)
    for hint in list(p.iter(qn("w:lastRenderedPageBreak"))):
        hint.getparent().remove(hint)
    pPr = p.find(qn("w:pPr"))
    if pPr is not None:
        pbb = pPr.find(qn("w:pageBreakBefore"))
        if pbb is not None:
            pPr.remove(pbb)
    return p


def pin_footer(doc, folio):
    """Write the page's fixed folio into the footer, replacing any PAGE field."""
    for section in doc.sections:
        section.different_first_page_header_footer = False
        for part in (section.footer, section.first_page_footer, section.even_page_footer):
            for para in part.paragraphs:
                for run in list(para.runs):
                    for el in list(run._r):
                        if el.tag in (qn("w:fldChar"), qn("w:instrText")):
                            run._r.remove(el)
                    run.text = ""
                if para.runs:
                    para.runs[0].text = folio
                else:
                    para.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    para.add_run(folio)


def prune_media(path):
    """Remove media parts that nothing in the document references any more."""
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if "word/_rels/document.xml.rels" not in names:
            return 0
        doc_xml = z.read("word/document.xml").decode("utf-8")
        rels_xml = z.read("word/_rels/document.xml.rels").decode("utf-8")
        keep_rels, dropped = [], []
        import re
        for m in re.finditer(r"<Relationship\b[^>]*/>", rels_xml):
            tag = m.group(0)
            rid = re.search(r'Id="([^"]+)"', tag)
            target = re.search(r'Target="([^"]+)"', tag)
            if target and target.group(1).startswith("media/") and rid and \
               f'r:id="{rid.group(1)}"' not in doc_xml and \
               f'r:embed="{rid.group(1)}"' not in doc_xml:
                dropped.append(target.group(1))
                continue
            keep_rels.append(tag)
        if not dropped:
            return 0
        new_rels = re.sub(r"<Relationship\b[^>]*/>", "\u0000", rels_xml)
        for tag in keep_rels:
            new_rels = new_rels.replace("\u0000", tag, 1)
        new_rels = new_rels.replace("\u0000", "")
        drop = {"word/" + d for d in dropped}
        tmp = path + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in z.infolist():
                if item.filename in drop:
                    continue
                data = new_rels.encode("utf-8") if item.filename == "word/_rels/document.xml.rels" \
                    else z.read(item.filename)
                zout.writestr(item, data)
    shutil.move(tmp, path)
    return len(drop)


def extract(page_number, out_path, folio):
    doc = Document(SRC)
    body, spans = page_spans(doc)
    start, end = spans[page_number - 1]
    keep = [clean(copy.deepcopy(el)) for el in body[start:end]]
    root = doc.element.body
    for el in list(root):
        if el.tag != SECT:
            root.remove(el)
    sect = root.find(SECT)
    for el in keep:
        (sect.addprevious(el) if sect is not None else root.append(el))
    pin_footer(doc, folio)
    doc.save(out_path)
    n = prune_media(out_path)
    return out_path, len(keep), n


full = f"{OUT}/Amarachi_Stella_Awazie_Project_Full.docx"
shutil.copyfile(SRC, full)
print("full project  :", full)

for num, name, folio in ((1, "Title_Page", "i"), (3, "Certification_Page", "iii")):
    p, kept, pruned = extract(num, f"{OUT}/Amarachi_Stella_Awazie_{name}.docx", folio)
    print(f"page {num} -> {p}  ({kept} elements kept, {pruned} media parts pruned)")
