"""Chequeo ATS: ¿lo que extrae una máquina de la HV coincide con lo que buscan?

No pretende imitar un ATS comercial. Revisa lo que hace perder candidatos
en el primer filtro: palabras clave ausentes, más de una página, tablas,
contacto ilegible y datos personales que no se deben poner.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document

from . import exportar
from .schema import Lang

RUBROS_DIR = Path(__file__).resolve().parents[2] / 'rubros'

_EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
_PHONE = re.compile(r'(\+?\d[\d\s().-]{6,}\d)')
_SENSIBLES = {
    'cédula / ID number': re.compile(
        r'\b(c\.?\s?c\.?\s?(no\.?)?\s?\d|cedula|documento de identidad)'
    ),
    'estado civil / marital status': re.compile(r'estado civil|marital status'),
    'fecha de nacimiento / date of birth': re.compile(r'fecha de nacimiento|date of birth'),
    'referencias familiares / family references': re.compile(r'referencias familiares'),
}


def normalizar(s: str) -> str:
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'\s+', ' ', s)


_RELLENO = {
    'de',
    'del',
    'la',
    'el',
    'los',
    'las',
    'y',
    'e',
    'en',
    'a',
    'con',
    'para',
    'por',
    'and',
    'of',
    'the',
    'in',
    'to',
}
_VENTANA_EXTRA = 2  # palabras de relleno toleradas entre los términos, en orden


def aparece(keyword: str, texto: str) -> bool:
    """¿Menciona `texto` la palabra clave? Coincidencia exacta o, si no, con todos sus
    términos significativos en orden y con a lo sumo 2 palabras de relleno entre ellos:
    «licencia C2» cuenta en «Licencia de conducción C2». Normaliza ambos argumentos.
    """
    kw, txt = normalizar(keyword), normalizar(texto)
    if kw in txt:
        return True
    terms = [t for t in re.findall(r'\w+', kw) if t not in _RELLENO]
    if len(terms) < 2:
        return False
    words = re.findall(r'\w+', txt)
    size = len(terms) + _VENTANA_EXTRA
    for i, w in enumerate(words):
        if w != terms[0]:
            continue
        pos = i
        for t in terms[1:]:
            try:
                pos = words.index(t, pos + 1, i + size)
            except ValueError:
                break
        else:
            return True
    return False


def palabras_clave_rubro(rubro: str, lang: Lang, rubros_dir: Path = RUBROS_DIR) -> list[str]:
    """Lee las líneas `- es: a, b` / `- en: a, b` de la sección de palabras clave."""
    path = rubros_dir / f'{rubro}.md'
    if not path.exists():
        raise FileNotFoundError(f'No existe la ficha de rubro {path}')
    text = path.read_text(encoding='utf-8')
    m = re.search(
        r'^## [^\n]*(Palabras clave|ATS keywords)[^\n]*$(.*?)(?=^## |\Z)', text, re.M | re.S
    )
    if not m:
        return []
    out: list[str] = []
    for line in re.findall(rf'^- {lang}:\s*(.+)$', m.group(2), re.M):
        out += [k.strip() for k in line.split(',') if k.strip()]
    return out


@dataclass
class Informe:
    paginas: int
    tablas: int
    correo: bool
    telefono: bool
    sensibles: list[str] = field(default_factory=list)
    encontradas: list[str] = field(default_factory=list)
    faltantes: list[str] = field(default_factory=list)
    prioritarias_faltantes: list[str] = field(default_factory=list)

    @property
    def cobertura(self) -> float:
        total = len(self.encontradas) + len(self.faltantes)
        return len(self.encontradas) / total if total else 1.0

    @property
    def alertas(self) -> list[str]:
        a = []
        if self.paginas > 1:
            a.append(f'La HV tiene {self.paginas} páginas: para cargos operativos, apunta a 1.')
        if self.tablas:
            a.append(f'{self.tablas} tabla(s) en el DOCX: muchos ATS las leen en desorden.')
        if not self.correo:
            a.append('No se detecta un correo en el texto extraído.')
        if not self.telefono:
            a.append('No se detecta un teléfono en el texto extraído.')
        a += [f'Dato que no debe ir en la HV: {s}' for s in self.sensibles]
        if self.prioritarias_faltantes:
            a.append(
                'La oferta pide y la HV no menciona: '
                + ', '.join(self.prioritarias_faltantes)
                + ' (agrégalas solo si son ciertas).'
            )
        return a

    def resumen(self) -> str:
        lines = [
            f'Páginas: {self.paginas} · Tablas: {self.tablas} · '
            f'Cobertura de palabras clave: {self.cobertura:.0%}',
        ]
        if self.encontradas:
            lines.append('Presentes: ' + ', '.join(self.encontradas))
        if self.faltantes:
            lines.append('Ausentes: ' + ', '.join(self.faltantes))
        lines += [f'⚠ {a}' for a in self.alertas] or ['Sin alertas.']
        return '\n'.join(lines)


def revisar(
    hv: str | Path,
    *,
    keywords: list[str] | None = None,
    oferta: str | None = None,
    docx: str | Path | None = None,
) -> Informe:
    """`hv` es el PDF que se va a enviar; `docx` (opcional) para contar tablas."""
    hv = Path(hv)
    raw = exportar.texto(hv)
    norm = normalizar(raw)
    keywords = keywords or []
    encontradas = [k for k in keywords if aparece(k, raw)]
    faltantes = [k for k in keywords if k not in encontradas]
    prioritarias = []
    if oferta:
        prioritarias = [k for k in faltantes if aparece(k, oferta)]
    tablas = len(Document(str(docx)).tables) if docx else 0
    return Informe(
        paginas=exportar.paginas(hv),
        tablas=tablas,
        correo=bool(_EMAIL.search(raw)),
        telefono=bool(_PHONE.search(raw)),
        sensibles=[k for k, rx in _SENSIBLES.items() if rx.search(norm)],
        encontradas=encontradas,
        faltantes=faltantes,
        prioritarias_faltantes=prioritarias,
    )
