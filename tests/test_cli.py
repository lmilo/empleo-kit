"""La CLI de punta a punta con CliRunner: flujos felices y mensajes ante entradas inválidas."""

import shutil
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from empleo_kit.cli import app, slug
from empleo_kit.schema import Candidato, cargar, txt

ROOT = Path(__file__).resolve().parents[1]
EJEMPLO = ROOT / 'plantillas' / 'candidato.example.yaml'
HAS_OFFICE = bool(shutil.which('soffice') and shutil.which('pdftotext') and shutil.which('pdfinfo'))
needs_office = pytest.mark.skipif(not HAS_OFFICE, reason='requiere LibreOffice y poppler')

runner = CliRunner()


def run(*args: str):
    return runner.invoke(app, list(args))


@pytest.fixture
def yml(tmp_path: Path) -> Path:
    dest = tmp_path / 'candidato.yaml'
    shutil.copy(EJEMPLO, dest)
    return dest


# --- init -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    'nombre,esperado',
    [
        ('Ana Pérez', 'ana-perez'),
        ('  José  Núñez-Ruiz ', 'jose-nunez-ruiz'),
        ('A.B. Çelik', 'a-b-celik'),
    ],
)
def test_slug(nombre, esperado):
    assert slug(nombre) == esperado


def test_init_crea_y_no_sobrescribe(tmp_path):
    r = run('init', 'Ana Pérez', '--datos', str(tmp_path))
    assert r.exit_code == 0
    creado = tmp_path / 'ana-perez' / 'candidato.yaml'
    assert creado.exists()
    creado.write_text('editado por la persona', encoding='utf-8')
    r = run('init', 'Ana Pérez', '--datos', str(tmp_path))
    assert r.exit_code == 1
    assert creado.read_text(encoding='utf-8') == 'editado por la persona'


# --- validar --------------------------------------------------------------------------


def test_validar_ejemplo(yml):
    r = run('validar', str(yml))
    assert r.exit_code == 0
    assert 'OK:' in r.output and 'experiencias' in r.output


def test_validar_avisa_traducciones_faltantes(yml, tmp_path):
    data = yaml.safe_load(yml.read_text(encoding='utf-8'))
    data['titular'] = 'Solo en español'
    solo_es = tmp_path / 'solo_es.yaml'
    solo_es.write_text(yaml.safe_dump(data, allow_unicode=True), encoding='utf-8')
    r = run('validar', str(solo_es), '--lang', 'en')
    assert r.exit_code == 0
    assert 'titular' in r.output and 'saldrán en español' in r.output


def test_validar_lang_invalido(yml):
    r = run('validar', str(yml), '--lang', 'fr')
    assert r.exit_code == 2
    assert 'Traceback' not in r.output


def test_validar_archivo_inexistente(tmp_path):
    r = run('validar', str(tmp_path / 'no-existe.yaml'))
    assert r.exit_code == 1
    assert 'no existe el archivo' in r.output
    assert 'Traceback' not in r.output


def test_validar_yaml_roto(tmp_path):
    roto = tmp_path / 'roto.yaml'
    roto.write_text('contacto: [\n', encoding='utf-8')
    r = run('validar', str(roto))
    assert r.exit_code == 1
    assert 'YAML' in r.output and 'Traceback' not in r.output


def test_validar_lista_campos_sin_filtrar_valores(tmp_path):
    """Los errores nombran el campo, nunca el valor recibido (ahí viajan datos personales)."""
    secreto = 'VALOR-PERSONAL-QUE-NO-DEBE-SALIR'
    malo = tmp_path / 'malo.yaml'
    malo.write_text(f'contacto:\n  nombre: {secreto}\n', encoding='utf-8')
    r = run('validar', str(malo))
    assert r.exit_code == 1
    assert 'contacto.telefono' in r.output and 'titular' in r.output
    assert secreto not in r.output
    assert 'Traceback' not in r.output


def test_validar_fecha_invalida(yml, tmp_path):
    data = yaml.safe_load(yml.read_text(encoding='utf-8'))
    data['experiencia'][0]['inicio'] = '2025/03'
    malo = tmp_path / 'fecha.yaml'
    malo.write_text(yaml.safe_dump(data, allow_unicode=True), encoding='utf-8')
    r = run('validar', str(malo))
    assert r.exit_code == 1
    assert 'experiencia.0.inicio' in r.output and 'AAAA-MM' in r.output


# --- esquema --------------------------------------------------------------------------


def test_esquema_rechaza_campos_desconocidos(yml):
    data = yaml.safe_load(yml.read_text(encoding='utf-8'))
    data['cedula'] = '123'
    with pytest.raises(ValueError):
        Candidato.model_validate(data)


def test_esquema_traducciones_faltantes_en_ingles():
    c = cargar(EJEMPLO)
    c.titular = 'Solo español'
    assert c.traducciones_faltantes('en') == ['titular']
    assert c.traducciones_faltantes('es') == []


def test_txt_toma_el_primer_idioma_si_no_hay_es():
    assert txt({'en': 'Hello'}, 'es') == 'Hello'
    assert txt(None, 'es') == ''


# --- hv + ats (necesitan LibreOffice y poppler) --------------------------------------


@needs_office
def test_hv_genera_docx_y_pdf_de_una_pagina(yml, tmp_path):
    out = tmp_path / 'salida'
    r = run('hv', str(yml), '--lang', 'en', '--out', str(out), '--nombre', 'cv')
    assert r.exit_code == 0, r.output
    assert (out / 'cv.docx').exists() and (out / 'cv.pdf').exists()
    assert '1 página' in r.output
    assert '⚠' not in r.output


@needs_office
def test_hv_sin_pdf(yml, tmp_path):
    out = tmp_path / 'salida'
    r = run('hv', str(yml), '--out', str(out), '--nombre', 'cv', '--no-pdf')
    assert r.exit_code == 0, r.output
    assert (out / 'cv.docx').exists() and not (out / 'cv.pdf').exists()


@needs_office
def test_ats_con_rubro_y_oferta(yml, tmp_path):
    out = tmp_path / 'salida'
    assert run('hv', str(yml), '--out', str(out), '--nombre', 'cv').exit_code == 0
    oferta = tmp_path / 'oferta.txt'
    oferta.write_text('Se requiere licencia C2 y manejo defensivo.', encoding='utf-8')
    r = run(
        'ats',
        str(out / 'cv.pdf'),
        '--rubro',
        'operativo-transporte',
        '--oferta',
        str(oferta),
        '--docx',
        str(out / 'cv.docx'),
    )
    assert r.exit_code == 0, r.output
    assert 'Páginas: 1' in r.output and 'Tablas: 0' in r.output
    assert 'Cobertura de palabras clave' in r.output


def test_ats_pdf_inexistente(tmp_path):
    r = run('ats', str(tmp_path / 'nada.pdf'))
    assert r.exit_code == 1
    assert 'no existe el archivo' in r.output and 'Traceback' not in r.output


def test_ats_rubro_inexistente_lista_opciones(tmp_path):
    pdf = tmp_path / 'x.pdf'
    pdf.write_bytes(b'%PDF-1.4')
    r = run('ats', str(pdf), '--rubro', 'inventado')
    assert r.exit_code == 1
    assert 'inventado' in r.output and 'operativo-transporte' in r.output


# --- registro -------------------------------------------------------------------------


def test_registro_ciclo_completo(tmp_path):
    csv = str(tmp_path / 'p.csv')
    url = 'https://co.computrabajo.com/oferta-1'
    r = run('registro', 'add', 'computrabajo', 'Conductor C2', url, '-a', csv, '--empresa', 'Demo')
    assert r.exit_code == 0 and 'Agregada' in r.output
    assert (
        'Ya estaba' in run('registro', 'add', 'computrabajo', 'Conductor C2', url, '-a', csv).output
    )

    assert run('registro', 'set', url, 'postulada', '-a', csv, '--notas', 'ok').exit_code == 0
    r = run('registro', 'list', '-a', csv, '--estado', 'postulada')
    assert '[postulada] Conductor C2' in r.output and '1 oferta(s).' in r.output
    assert '0 oferta(s).' in run('registro', 'list', '-a', csv, '--estado', 'guardada').output


def test_registro_errores(tmp_path):
    csv = str(tmp_path / 'p.csv')
    r = run('registro', 'set', 'https://x/9', 'postulada', '-a', csv)
    assert r.exit_code == 1 and 'No encontré' in r.output
    run('registro', 'add', 'p', 'c', 'https://x/1', '-a', csv)
    r = run('registro', 'set', 'https://x/1', 'inventado', '-a', csv)
    assert r.exit_code == 1 and 'estado inválido' in r.output and 'Traceback' not in r.output
    r = run('registro', 'add', 'p', 'c', 'https://x/2', '-a', csv, '--estado', 'inventado')
    assert r.exit_code == 1 and 'estado inválido' in r.output
