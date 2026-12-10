import base64
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from empleo_kit import ats, exportar, hv, registro
from empleo_kit.schema import Candidato, Experiencia, cargar, txt

ROOT = Path(__file__).resolve().parents[1]
EJEMPLO = ROOT / 'plantillas' / 'candidato.example.yaml'
HAS_OFFICE = bool(shutil.which('soffice') and shutil.which('pdftotext'))
needs_office = pytest.mark.skipif(not HAS_OFFICE, reason='requiere LibreOffice y poppler')

# PNG 1x1 para probar la foto flotante sin depender de Pillow
PNG = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
)


def test_ejemplo_valida():
    c = cargar(EJEMPLO)
    assert c.preferencias.rubro == 'operativo-transporte'
    assert c.traducciones_faltantes('en') == []


def test_txt_cae_al_espanol():
    assert txt({'es': 'Hola'}, 'en') == 'Hola'
    assert txt('Hola', 'en') == 'Hola'


def test_fechas_invalidas():
    with pytest.raises(ValueError):
        Experiencia(cargo='x', empresa='y', inicio='2025/03')


def test_periodo():
    e = Experiencia(cargo='x', empresa='y', inicio='2025-03', fin='actual')
    assert hv.periodo(e, 'es') == 'Mar. 2025 – actual'
    assert hv.periodo(e, 'en') == 'Mar 2025 – Present'
    assert (
        hv.periodo(Experiencia(cargo='x', empresa='y', duracion_texto='19 meses'), 'es')
        == '19 meses'
    )


def test_docx_sin_tablas_y_con_foto(tmp_path):
    data = yaml.safe_load(EJEMPLO.read_text(encoding='utf-8'))
    data['foto'] = 'foto.png'
    (tmp_path / 'foto.png').write_bytes(PNG)
    c = Candidato.model_validate(data)
    out = hv.render(c, 'es', tmp_path / 'hv.docx', base_dir=tmp_path)
    from docx import Document

    doc = Document(str(out))
    assert len(doc.tables) == 0
    assert 'wp:anchor' in doc.element.xml  # foto flotante, no en línea
    texto = '\n'.join(p.text for p in doc.paragraphs)
    assert 'EXPERIENCIA LABORAL' in texto
    assert 'cédula' not in texto.lower()


@needs_office
@pytest.mark.parametrize('lang,palabra', [('es', 'Experiencia laboral'), ('en', 'Work experience')])
def test_pdf_una_pagina(tmp_path, lang, palabra):
    c = cargar(EJEMPLO)
    pdf = exportar.docx_a_pdf(hv.render(c, lang, tmp_path / f'hv-{lang}.docx'))
    assert exportar.paginas(pdf) == 1
    assert palabra.upper() in exportar.texto(pdf)


@needs_office
def test_ats(tmp_path):
    rubros = tmp_path / 'rubros'
    rubros.mkdir()
    (rubros / 'x.md').write_text(
        '# X\n\n## Palabras clave ATS / ATS keywords\n- es: licencia C2, conducción preventiva, '
        'montacargas\n- en: forklift\n\n## Otra\n- es: no-cuenta\n',
        encoding='utf-8',
    )
    kws = ats.palabras_clave_rubro('x', 'es', rubros)
    assert kws == ['licencia C2', 'conducción preventiva', 'montacargas']
    pdf = exportar.docx_a_pdf(hv.render(cargar(EJEMPLO), 'es', tmp_path / 'hv.docx'))
    inf = ats.revisar(pdf, keywords=kws, oferta='Se requiere manejo de montacargas')
    assert 'conducción preventiva' in inf.encontradas
    assert inf.prioritarias_faltantes == ['montacargas']
    assert inf.correo and inf.telefono and not inf.sensibles


def test_rubros_del_repo_tienen_palabras_clave():
    fichas = sorted((ROOT / 'rubros').glob('*.md'))
    assert len(fichas) >= 9
    for f in fichas:
        for lang in ('es', 'en'):
            assert ats.palabras_clave_rubro(f.stem, lang, ROOT / 'rubros'), f'{f.name} {lang}'


def test_registro(tmp_path):
    csv = tmp_path / 'p.csv'
    p = registro.Postulacion(portal='computrabajo', cargo='Conductor', url='https://x/1')
    assert registro.agregar(csv, p)
    assert not registro.agregar(csv, p)  # no duplica
    assert registro.cambiar_estado(csv, 'https://x/1', 'postulada')
    [f] = registro.leer(csv)
    assert f.estado == 'postulada' and f.fecha
    with pytest.raises(ValueError):
        registro.cambiar_estado(csv, 'https://x/1', 'inventado')


def test_datos_reales_no_se_versionan():
    """Todo lo que haya en datos/ debe estar ignorado por git (salvo .gitkeep)."""
    if not (ROOT / '.git').exists():
        pytest.skip('no es un repo git')
    out = subprocess.run(
        ['git', 'ls-files', '--others', '--cached', '--exclude-standard', 'datos/'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert [f for f in out if f != 'datos/.gitkeep'] == []


@needs_office
def test_ejemplos_publicados_solo_tienen_datos_ficticios():
    """Los PDF de ejemplos/ solo traen correos @example.com y teléfonos de la plantilla."""
    import re

    plantilla = EJEMPLO.read_text(encoding='utf-8')
    pdfs = sorted((ROOT / 'ejemplos').rglob('*.pdf'))
    assert pdfs
    for pdf in pdfs:
        t = exportar.texto(pdf)
        correos = re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', t)
        assert all(c.endswith('@example.com') for c in correos), pdf.name
        telefonos = re.findall(r'\b3\d{2} \d{3} \d{4}\b', t)
        assert all(tel in plantilla for tel in telefonos), pdf.name
        sin_tel = re.sub(r'\b3\d{2} \d{3} \d{4}\b', '', t)
        assert not re.search(r'[1-9]\d{6,}', sin_tel.replace(' ', '')), (
            f'número largo en {pdf.name}'
        )


def test_aparece_tolera_palabras_intermedias():
    assert ats.aparece('licencia C2', 'Licencia de conducción C2 vigente')
    assert ats.aparece('Conducción preventiva', 'conduccion PREVENTIVA')
    assert not ats.aparece('licencia C2', 'Licencia B1. Curso de C2 de inglés, hace años y años')
    assert not ats.aparece('manejo defensivo', 'manejo de montacargas')
    assert not ats.aparece('rutas', 'ruta')  # un solo término: solo coincidencia exacta
