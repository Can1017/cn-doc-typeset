#!/usr/bin/env python3
"""Inspect a compiled PDF on macOS: print page count, outline, clickable links, and render PNG previews."""

from __future__ import annotations
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="核验 PDF 页数、书签大纲、可点击链接并渲染关键页 PNG 供视觉检查")
    ap.add_argument("pdf", help="PDF 文件路径")
    ap.add_argument("--pages", default="auto", help="要渲染的页码，逗号分隔（如 1,2,5）或 auto（前 3 页 + 末页）或 all")
    ap.add_argument("--out-dir", default="/tmp/pdf_inspect", help="PNG 输出目录（默认 /tmp/pdf_inspect）")
    ap.add_argument("--scale", type=float, default=1.6, help="渲染倍率（默认 1.6）")
    args = ap.parse_args()

    pdf_path = Path(args.pdf).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if sys.platform != "darwin":
        raise SystemExit("inspect_pdf.py 依赖 macOS PDFKit；非 macOS 环境请改用 pypdfium2/pdftoppm。")

    swift_code = f"""
import PDFKit
import AppKit
import Foundation

let url = URL(fileURLWithPath: "{pdf_path}")
guard let doc = PDFDocument(url: url) else {{
    fputs("ERROR: Cannot open PDF\\n", stderr)
    exit(1)
}}
let total = doc.pageCount
print("PDF Pages: \\(total)")

var totalLinks = 0
for i in 0..<total {{
    if let p = doc.page(at: i) {{
        let c = p.annotations.filter {{ $0.type == "Link" }}.count
        totalLinks += c
        if i < 4 && c > 0 {{
            print("  Page \\(i+1) clickable links: \\(c)")
        }}
    }}
}}
print("Total clickable links: \\(totalLinks)")

if let root = doc.outlineRoot {{
    print("Outline bookmarks:")
    func walk(_ n: PDFOutline, _ depth: Int) {{
        for i in 0..<n.numberOfChildren {{
            if let c = n.child(at: i) {{
                if let l = c.label, let d = c.destination, let pg = d.page {{
                    let idx = doc.index(for: pg) + 1
                    let pad = String(repeating: "  ", count: depth)
                    print("  \\(pad)p.\\(idx)  \\(l)")
                }}
                if depth < 2 {{ walk(c, depth + 1) }}
            }}
        }}
    }}
    walk(root, 0)
}}

let pageArg = "{args.pages}"
var targets: [Int] = []
if pageArg == "all" {{
    targets = Array(1...total)
}} else if pageArg == "auto" {{
    let s = Set<Int>([1, 2, 3, total])
    targets = s.filter {{ $0 >= 1 && $0 <= total }}.sorted()
}} else {{
    targets = pageArg.split(separator: ",").compactMap {{ Int($0.trimmingCharacters(in: .whitespaces)) }}.filter {{ $0 >= 1 && $0 <= total }}
}}

let scale: CGFloat = {args.scale}
for pNum in targets {{
    let page = doc.page(at: pNum - 1)!
    let rect = page.bounds(for: .mediaBox)
    let imgSize = NSSize(width: rect.width * scale, height: rect.height * scale)
    let img = NSImage(size: imgSize)
    img.lockFocus()
    NSColor.white.set()
    NSRect(origin: .zero, size: imgSize).fill()
    let ctx = NSGraphicsContext.current!.cgContext
    ctx.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: ctx)
    img.unlockFocus()
    if let tiff = img.tiffRepresentation,
       let rep = NSBitmapImageRep(data: tiff),
       let png = rep.representation(using: .png, properties: [:]) {{
        let out = "{out_dir}/p" + String(format: "%02d", pNum) + ".png"
        try! png.write(to: URL(fileURLWithPath: out))
        print("Rendered: \\(out)")
    }}
}}
"""
    subprocess.run(["swift", "-e", swift_code], check=True)


if __name__ == "__main__":
    main()
