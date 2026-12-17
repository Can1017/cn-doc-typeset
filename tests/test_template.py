"""Run with python-docx, typst, pymupdf and pandoc installed."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf
from docx import Document
from docx.shared import Mm, Pt

BUILD = Path(__file__).resolve().parents[1] / "scripts" / "build_doc.py"


def test_template():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        ref = root / "ref.docx"
        word = Document()
        word.sections[0].left_margin = Mm(23)
        word.sections[0].header.paragraphs[0].text = "SENTINEL-HEADER"
        word.styles["Heading 1"].font.size = Pt(19)
        word.styles["Normal"].font.size = Pt(13)
        word.styles["Heading 1"].paragraph_format.space_before = Pt(10)
        word.styles["Heading 1"].paragraph_format.space_after = Pt(4)
        word.styles["Normal"].paragraph_format.space_after = Pt(0)
        word.styles["Normal"].paragraph_format.line_spacing = Pt(22)
        p = word.add_paragraph("SENTINEL-TITLE")
        p.alignment = 1
        p.runs[0].bold = True
        p.runs[0].font.size = Pt(21)
        word.add_paragraph("SENTINEL-BODY")
        word.save(ref)
        original = ref.read_bytes()
        md = root / "sample.md"
        md.write_text(
            "---\ntitle: New title\n---\n\n# Introduction\n\nThis paragraph has enough content to find a body size. "
            + "Sample text demonstrates body formatting and tests reference extraction.\n\n> [!TIP]\n> $x^2$\n",
            encoding="utf-8",
        )

        def run(stem, *args, success=True):
            result = subprocess.run(
                [sys.executable, str(BUILD), str(md), "-o", str(root / stem), *args],
                check=False,
                capture_output=True,
                text=True,
            )
            assert (result.returncode == 0) == success, result.stderr
            if success:
                doc = Document(root / (stem + ".docx"))
                assert len(doc.element.xpath("//m:oMath")) == 1
                with ZipFile(root / (stem + ".docx")) as z:
                    assert not any(
                        b"SENTINEL" in z.read(n)
                        for n in z.namelist()
                        if n.endswith(".xml")
                    )
                return doc

        default = run("base")
        assert default.styles["Normal"].font.size.pt == 12
        assert abs(default.sections[0].left_margin.mm - 30) < 0.05
        example = run("styled", "--template", str(ref))
        assert example.styles["Title"].font.size.pt == 21
        assert example.styles["Heading 1"].font.size.pt == 19
        assert example.styles["Normal"].font.size.pt == 13
        assert example.styles["Heading 1"].paragraph_format.space_before.pt == 10
        assert example.styles["Heading 1"].paragraph_format.space_after.pt == 4
        assert example.styles["Normal"].paragraph_format.space_after.pt == 0
        assert abs(example.sections[0].left_margin.mm - 23) < 0.05
        with pymupdf.open(root / "styled.pdf") as src:
            assert "SENTINEL" not in src[0].get_text()
            spans = [
                s
                for b in src[0].get_text("dict")["blocks"]
                for l in b.get("lines", [])
                for s in l["spans"]
            ]
            baselines = sorted(
                {
                    round(s["origin"][1], 2)
                    for s in spans
                    if abs(s["size"] - 13) < 0.01 and len(s["text"]) > 5
                }
            )
            assert (
                len(baselines) >= 2 and abs(baselines[1] - baselines[0] - 22) < 0.1
            ), baselines
            assert any(
                "Introduction" in s["text"] and abs(s["size"] - 19) < 0.1 for s in spans
            )
        via_pdf = run("pdf_in", "--template", str(root / "styled.pdf"))
        assert via_pdf.styles["Normal"].font.size.pt == 13
        run("ref", "--template", str(ref), success=False)
        assert ref.read_bytes() == original
        print(
            "Template extraction, fallback, math, privacy and overwrite tests passed."
        )


if __name__ == "__main__":
    test_template()
