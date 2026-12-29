#!/usr/bin/env python3
"""Converte MANUAL-COMPLETO.md em HTML estilizado e gera MANUAL-COMPLETO.pdf via LibreOffice."""
from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
MD = DOCS / "usuario" / "MANUAL-COMPLETO.md"
PDF = DOCS / "usuario" / "MANUAL-COMPLETO.pdf"


def inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
    t = t.replace("•", "&#8226;")
    return t


def md_to_html(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    in_ul = in_ol = in_code = False
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            if in_code:
                out.append("</pre>")
                in_code = False
            else:
                out.append("<pre>")
                in_code = True
            i += 1
            continue
        if in_code:
            out.append(html.escape(line))
            i += 1
            continue
        if not line.strip():
            if in_ul:
                out.append("</ul>"); in_ul = False
            if in_ol:
                out.append("</ol>"); in_ol = False
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        # tabela
        if line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            if in_ul:
                out.append("</ul>"); in_ul = False
            if in_ol:
                out.append("</ol>"); in_ol = False
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                cells += [""] * (len(header) - len(cells))
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells[:len(header)]) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        # listas
        m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            if in_ol:
                out.append("</ol>"); in_ol = False
            if not in_ul:
                out.append("<ul>"); in_ul = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue
        m = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if m:
            if in_ul:
                out.append("</ul>"); in_ul = False
            if not in_ol:
                out.append("<ol>"); in_ol = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue
        if line.startswith(">"):
            if in_ul:
                out.append("</ul>"); in_ul = False
            if in_ol:
                out.append("</ol>"); in_ol = False
            out.append(f"<blockquote>{inline(line.lstrip('> ').strip())}</blockquote>")
            i += 1
            continue
        if in_ul:
            out.append("</ul>"); in_ul = False
        if in_ol:
            out.append("</ol>"); in_ol = False
        out.append(f"<p>{inline(line)}</p>")
        i += 1
    if in_ul:
        out.append("</ul>")
    if in_ol:
        out.append("</ol>")
    if in_code:
        out.append("</pre>")
    body = "\n".join(out)
    css = """
    @page { size: A4; margin: 13mm 12mm 14mm 12mm; }
    body { font-family: "Liberation Sans", Arial, sans-serif; font-size: 9.2pt; line-height: 1.38; color: #171A20; }
    h1 { font-size: 21pt; color: #111318; border-bottom: 2px solid #2A2F39; padding-bottom: 6px; margin: 0 0 4px 0; }
    h2 { font-size: 13.5pt; color: #111318; margin: 18px 0 6px 0; border-bottom: 1px solid #C3CBD6; padding-bottom: 2px; page-break-after: avoid; }
    h3 { font-size: 10.5pt; color: #1E222A; margin: 12px 0 4px 0; page-break-after: avoid; }
    h4 { font-size: 9.6pt; color: #2A2F39; margin: 9px 0 3px 0; page-break-after: avoid; }
    p { margin: 3px 0; }
    ul, ol { margin: 3px 0 6px 18px; padding: 0; }
    li { margin: 1.5px 0; }
    code { font-family: "Liberation Mono", monospace; font-size: 8pt; background: #EEF2F6; padding: 0 2px; }
    pre { font-family: "Liberation Mono", monospace; font-size: 8pt; background: #EEF2F6; padding: 6px; border-left: 3px solid #56606E; white-space: pre-wrap; }
    table { border-collapse: collapse; width: 100%; margin: 5px 0 9px 0; font-size: 7.3pt; page-break-inside: auto; }
    th { background: #1E222A; color: #FFFFFF; text-align: left; padding: 3px 4px; border: 1px solid #3C434F; }
    td { padding: 2.5px 4px; border: 1px solid #C3CBD6; vertical-align: top; }
    tr { page-break-inside: avoid; }
    blockquote { margin: 6px 0; padding: 6px 8px; background: #F4F6F9; border-left: 3px solid #C3CBD6; font-size: 8.8pt; }
    strong { color: #111318; }
    """
    return f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>KORVETLIA SUITE — Manual Completo</title><style>{css}</style></head><body>{body}</body></html>"


def main():
    html_text = md_to_html(MD.read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp(prefix="kv_manual_"))
    html_path = tmp / "MANUAL-COMPLETO.html"
    html_path.write_text(html_text, encoding="utf-8")
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    r = subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(html_path)], capture_output=True, text=True, timeout=600)
    produced = tmp / "MANUAL-COMPLETO.pdf"
    if not produced.exists():
        raise SystemExit(f"falha ao gerar PDF: {r.stderr[-500:]}")
    shutil.copy2(produced, PDF)
    print("PDF gerado:", PDF, PDF.stat().st_size, "bytes")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
