"""DOCX → PDF con LibreOffice, y lectura del PDF con poppler para verificar."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path


class HerramientaFaltante(RuntimeError):
    pass


def _need(cmd: str, pista: str) -> str:
    path = shutil.which(cmd)
    if not path:
        raise HerramientaFaltante(f'No encuentro `{cmd}`. {pista}')
    return path


def docx_a_pdf(docx: str | Path, outdir: str | Path | None = None) -> Path:
    docx = Path(docx).resolve()
    outdir = Path(outdir or docx.parent).resolve()
    soffice = _need('soffice', 'Instala LibreOffice (apt install libreoffice-writer).')
    subprocess.run(
        [soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(outdir), str(docx)],
        check=True,
        capture_output=True,
        timeout=180,
    )
    pdf = outdir / f'{docx.stem}.pdf'
    if not pdf.exists():
        raise RuntimeError(f'LibreOffice no generó {pdf}')
    return pdf


def paginas(pdf: str | Path) -> int:
    pdfinfo = _need('pdfinfo', 'Instala poppler-utils.')
    out = subprocess.run([pdfinfo, str(pdf)], check=True, capture_output=True, text=True).stdout
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else 0


def texto(pdf: str | Path) -> str:
    """Lo que 've' un ATS: el texto plano extraído del PDF."""
    pdftotext = _need('pdftotext', 'Instala poppler-utils.')
    return subprocess.run(
        [pdftotext, '-layout', str(pdf), '-'], check=True, capture_output=True, text=True
    ).stdout
