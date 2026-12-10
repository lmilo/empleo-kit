"""Render de la hoja de vida en DOCX (ES/EN), plantilla ATS de una página.

Reglas de la plantilla, pensadas para que los ATS la lean bien:
- una sola columna, sin tablas ni cuadros de texto;
- títulos de sección estándar ("Experiencia laboral" / "Work experience");
- fechas a la derecha con tabulador, no con espacios;
- sin cédula, fecha de nacimiento, estado civil ni referencias familiares.
"""

from __future__ import annotations

import copy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt, RGBColor, Twips
from docx.text.paragraph import Paragraph

from .schema import Candidato, Experiencia, Lang, txt

FONT = 'Calibri'
INK = RGBColor(0x1F, 0x29, 0x37)
ACCENT = RGBColor(0x1D, 0x4E, 0x89)
MUTED = RGBColor(0x4B, 0x55, 0x63)
RIGHT_TAB = Twips(9840)

LABELS: dict[Lang, dict[str, str]] = {
    'es': {
        'perfil': 'Perfil profesional',
        'competencias': 'Competencias',
        'experiencia': 'Experiencia laboral',
        'educacion': 'Educación',
        'idiomas': 'Idiomas',
        'referencias': 'Referencias',
        'laboral': 'Laborales',
        'personal': 'Personales',
        'actual': 'actual',
        'licencia': 'Licencia de conducción {cat}',
        'desde': ' vigente desde {anio}',
    },
    'en': {
        'perfil': 'Professional summary',
        'competencias': 'Skills',
        'experiencia': 'Work experience',
        'educacion': 'Education',
        'idiomas': 'Languages',
        'referencias': 'References',
        'laboral': 'Professional',
        'personal': 'Personal',
        'actual': 'Present',
        'licencia': "{cat} driver's license",
        'desde': ' (held since {anio})',
    },
}

MONTHS: dict[Lang, list[str]] = {
    'es': [
        'ene.',
        'feb.',
        'mar.',
        'abr.',
        'may.',
        'jun.',
        'jul.',
        'ago.',
        'sep.',
        'oct.',
        'nov.',
        'dic.',
    ],
    'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
}


def _ym(value: str, lang: Lang) -> str:
    if value == 'actual':
        return LABELS[lang]['actual']
    year, month = value.split('-')
    return f'{MONTHS[lang][int(month) - 1]} {year}'


def periodo(e: Experiencia, lang: Lang) -> str:
    if e.inicio:
        fin = _ym(e.fin, lang) if e.fin else ''
        out = f'{_ym(e.inicio, lang)} – {fin}'.rstrip(' –')
        return out[0].upper() + out[1:]
    return txt(e.duracion_texto, lang)


def licencia_texto(cat: str, desde: int | None, nota: str, lang: Lang) -> str:
    out = LABELS[lang]['licencia'].format(cat=cat)
    if desde:
        out += LABELS[lang]['desde'].format(anio=desde)
    if nota:
        out += f' ({nota})'
    return out


def _run(p: Paragraph, text: str, *, size: float = 9.5, bold: bool = False, color: RGBColor = INK):
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return r


def _spacing(p: Paragraph, before: float = 0, after: float = 0) -> None:
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)


def _bottom_border(p: Paragraph) -> None:
    ppr = p._p.get_or_add_pPr()
    ppr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" '
            f'w:color="{ACCENT}"/></w:pBdr>'
        )
    )


def _float_right(run, path: Path, width_pt: float, height_pt: float) -> None:
    """Inserta la foto flotando a la derecha del margen (el texto la rodea)."""
    inline_shape = run.add_picture(str(path), width=Pt(width_pt), height=Pt(height_pt))
    inline = inline_shape._inline
    anchor = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "pic", "r")} distT="0" distB="0" distL="114300" '
        'distR="0" simplePos="0" relativeHeight="251658240" behindDoc="0" locked="0" '
        'layoutInCell="1" allowOverlap="1">'
        '<wp:simplePos x="0" y="0"/>'
        '<wp:positionH relativeFrom="margin"><wp:align>right</wp:align></wp:positionH>'
        '<wp:positionV relativeFrom="paragraph"><wp:posOffset>0</wp:posOffset></wp:positionV>'
        '</wp:anchor>'
    )
    anchor.append(copy.deepcopy(inline.find(qn('wp:extent'))))
    anchor.append(parse_xml(f'<wp:effectExtent {nsdecls("wp")} l="0" t="0" r="0" b="0"/>'))
    anchor.append(parse_xml(f'<wp:wrapSquare {nsdecls("wp")} wrapText="left"/>'))
    for tag in ('wp:docPr', 'wp:cNvGraphicFramePr', 'a:graphic'):
        anchor.append(copy.deepcopy(inline.find(qn(tag))))
    inline.getparent().replace(inline, anchor)


class _Builder:
    def __init__(self, c: Candidato, lang: Lang, base_dir: Path):
        self.c, self.lang, self.base_dir = c, lang, base_dir
        self.L = LABELS[lang]
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Twips(12240), Twips(15840)  # carta
        sec.top_margin, sec.bottom_margin = Twips(600), Twips(500)
        sec.left_margin = sec.right_margin = Twips(1200)
        normal = self.doc.styles['Normal']
        normal.font.name = FONT
        normal.font.size = Pt(9.5)
        normal.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
        normal.paragraph_format.space_after = Pt(0)
        self.doc.core_properties.author = c.contacto.nombre
        self.doc.core_properties.title = f'{c.contacto.nombre} - {txt(c.titular, lang)}'

    def para(self, before: float = 0, after: float = 0) -> Paragraph:
        p = self.doc.add_paragraph()
        _spacing(p, before, after)
        return p

    def section(self, title: str) -> None:
        p = self.para(6, 3)
        p.paragraph_format.keep_with_next = True
        _bottom_border(p)
        _run(p, title.upper(), size=11.5, bold=True, color=ACCENT)

    def bullet(self, text: str) -> None:
        p = self.doc.add_paragraph(style='List Bullet')
        _spacing(p, 0, 1)
        p.paragraph_format.left_indent = Twips(360)
        p.paragraph_format.first_line_indent = Twips(-240)
        _run(p, text)

    def line_with_date(self, bold: str, rest: str, right: str, before: float = 3.5) -> None:
        p = self.para(before, 0.5)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.tab_stops.add_tab_stop(RIGHT_TAB, WD_TAB_ALIGNMENT.RIGHT)
        _run(p, bold, size=11, bold=True)
        if rest:
            _run(p, f' | {rest}', size=11)
        if right:
            _run(p, f'\t{right}', size=10, color=MUTED)

    def build(self) -> Document:
        c, lang, L = self.c, self.lang, self.L
        ct = c.contacto

        p = self.para()
        if c.foto:
            _float_right(p.add_run(), self.base_dir / c.foto, 66, 88.5)
        _run(p, ct.nombre.upper(), size=20, bold=True)
        _run(self.para(2, 4), txt(c.titular, lang), size=12.5, bold=True, color=ACCENT)
        contacto = [ct.ciudad, ct.telefono, ct.correo] + ([ct.linkedin] if ct.linkedin else [])
        _run(self.para(0, 19), '  ·  '.join(contacto), color=MUTED)

        self.section(L['perfil'])
        _run(self.para(0, 3), txt(c.perfil, lang))

        if c.competencias or c.licencias:
            self.section(L['competencias'])
            for lic in c.licencias:
                self.bullet(licencia_texto(lic.categoria, lic.desde, txt(lic.nota, lang), lang))
            for comp in c.competencias:
                self.bullet(txt(comp, lang))

        if c.experiencia:
            self.section(L['experiencia'])
            for e in c.experiencia:
                self.line_with_date(txt(e.cargo, lang), e.empresa, periodo(e, lang))
                for f in e.funciones:
                    self.bullet(txt(f, lang))

        if c.educacion:
            self.section(L['educacion'])
            for ed in c.educacion:
                self.line_with_date(
                    txt(ed.titulo, lang), ed.institucion, str(ed.anio or ''), before=0
                )

        if c.idiomas:
            self.section(L['idiomas'])
            for i in c.idiomas:
                self.bullet(f'{txt(i.idioma, lang)}: {txt(i.nivel, lang)}')

        if c.mostrar_referencias and c.referencias:
            self.section(L['referencias'])
            for tipo in ('laboral', 'personal'):
                refs = [r for r in c.referencias if r.tipo == tipo]
                if not refs:
                    continue
                p = self.para(3 if tipo == 'personal' else 0, 1.5)
                p.paragraph_format.keep_with_next = True
                _run(p, L[tipo], bold=True)
                for r in refs:
                    rel = txt(r.relacion, lang)
                    self.bullet(f'{r.nombre}{", " + rel if rel else ""}: {r.telefono}')
        return self.doc


def render(c: Candidato, lang: Lang, out: str | Path, base_dir: str | Path = '.') -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    _Builder(c, lang, Path(base_dir)).build().save(out)
    return out
