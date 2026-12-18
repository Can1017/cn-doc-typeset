"""Native macOS export for DOCX files generated in the current build only."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def render(docx, pdf):
    import pymupdf
    from docx import Document
    from docx.oxml.ns import qn

    if (
        sys.platform != "darwin"
        or not Path("/Applications/Microsoft Word.app").is_dir()
    ):
        raise ValueError("原生导出需要 macOS 上已完成首次启动的 Microsoft Word")
    with tempfile.TemporaryDirectory(prefix="cnprint") as folder:
        root = Path(folder)
        src = root / (root.name + ".docx")
        dest = src.with_suffix(".pdf")
        sample = Document(docx)
        # Avoid global prompts. Request only TOC page refreshes on this copy.
        for node in sample.settings.element.xpath("./w:updateFields"):
            node.getparent().remove(node)
        for field in sample.element.xpath("//w:fldChar"):
            field.attrib.pop(qn("w:dirty"), None)
        sample.save(src)
        try:
            result = subprocess.run(
                [
                    "/usr/bin/osascript",
                    str(Path(__file__).with_name("render_word.applescript")),
                    str(src),
                    str(dest),
                    src.name,
                ],
                timeout=130,
                check=False,
                capture_output=True,
                text=True,
            )
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Word 响应超时，请检查是否有对话框等待处理") from exc
        if result.returncode or not dest.is_file():
            raise ValueError(
                "Microsoft Word 未完成导出，请检查自动化权限和 Word 状态 "
                + result.stderr.strip()
            )
        with pymupdf.open(dest) as doc:
            if not len(doc) or not doc.is_pdf:
                raise ValueError("Word 返回的 PDF 无效")
            print(f"Microsoft Word {result.stdout.strip()} · {len(doc)} 页")
        shutil.copyfile(dest, pdf)
