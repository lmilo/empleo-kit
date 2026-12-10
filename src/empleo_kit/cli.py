"""CLI: `empleo-kit init | validar | hv | ats | registro ...`"""

from __future__ import annotations

import functools
import re
import shutil
import subprocess
import unicodedata
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any

import typer
import yaml
from pydantic import ValidationError

from . import ats as ats_mod
from . import exportar
from . import hv as hv_mod
from . import registro as reg
from .schema import cargar

ROOT = Path(__file__).resolve().parents[2]
EJEMPLO = ROOT / 'plantillas' / 'candidato.example.yaml'

# show_locals=False: un traceback con variables locales volcaría datos reales del candidato.
app = typer.Typer(
    help='Hoja de vida ATS y registro de postulaciones / ATS résumé and job tracker.',
    no_args_is_help=True,
    pretty_exceptions_show_locals=False,
)
registro_app = typer.Typer(
    help='Registro de postulaciones (CSV).',
    no_args_is_help=True,
    pretty_exceptions_show_locals=False,
)
app.add_typer(registro_app, name='registro')

Lang = Annotated[str, typer.Option('--lang', '-l', help='es | en')]


def slug(nombre: str) -> str:
    s = unicodedata.normalize('NFKD', nombre.lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def _fail(msg: str) -> typer.Exit:
    typer.echo(f'Error: {msg}', err=True)
    return typer.Exit(1)


def _errores(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Convierte los fallos esperables en un mensaje claro y código de salida 1.

    Los errores de validación se listan por campo y SIN el valor recibido: ahí viajan
    los datos personales del candidato.
    """

    @functools.wraps(fn)
    def inner(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except FileNotFoundError as e:
            raise _fail(f'no existe el archivo {e.filename or e}') from None
        except yaml.YAMLError:
            raise _fail(
                'el YAML no se puede leer (revisa sangrías, comillas y corchetes).'
            ) from None
        except ValidationError as e:
            campos = '\n'.join(
                f'  · {".".join(str(x) for x in err["loc"]) or "(raíz)"}: {err["msg"]}'
                for err in e.errors(include_input=False, include_url=False)
            )
            raise _fail(f'candidato.yaml no es válido:\n{campos}') from None
        except exportar.HerramientaFaltante as e:
            raise _fail(str(e)) from None
        except subprocess.CalledProcessError:
            raise _fail(
                'falló una herramienta externa; ¿el archivo es un PDF/DOCX válido?'
            ) from None
        except ValueError as e:
            raise _fail(str(e)) from None

    return inner


def _lang(value: str) -> str:
    if value not in ('es', 'en'):
        raise typer.BadParameter('usa es o en')
    return value


@app.command()
@_errores
def init(nombre: str, datos: Path = Path('datos')) -> None:
    """Crea datos/<slug>/candidato.yaml a partir de la plantilla (carpeta ignorada por git)."""
    dest = datos / slug(nombre)
    dest.mkdir(parents=True, exist_ok=True)
    yml = dest / 'candidato.yaml'
    if yml.exists():
        typer.echo(f'Ya existe {yml}; no lo sobrescribo.')
        raise typer.Exit(1)
    shutil.copy(EJEMPLO, yml)
    typer.echo(f'Creado {yml}. Reemplaza los datos de ejemplo por los reales.')


@app.command()
@_errores
def validar(candidato: Path, lang: Lang = 'es') -> None:
    """Valida el YAML y avisa qué textos no tienen traducción."""
    c = cargar(candidato)
    typer.echo(
        f'OK: {c.contacto.nombre} · {len(c.experiencia)} experiencias · '
        f'{len(c.respuestas_confirmadas)} respuestas confirmadas'
    )
    faltan = c.traducciones_faltantes(_lang(lang))  # type: ignore[arg-type]
    if faltan:
        typer.echo(f'Sin versión "{lang}" (saldrán en español): ' + ', '.join(faltan))


@app.command()
@_errores
def hv(
    candidato: Path,
    lang: Lang = 'es',
    out: Annotated[Path | None, typer.Option(help='Carpeta de salida')] = None,
    nombre: Annotated[str | None, typer.Option(help='Nombre de archivo sin extensión')] = None,
    pdf: bool = True,
) -> None:
    """Genera la HV en DOCX (y PDF) desde candidato.yaml."""
    lang = _lang(lang)
    c = cargar(candidato)
    outdir = out or candidato.parent / 'hv'
    base = nombre or f'HV {c.contacto.nombre} - {lang.upper()}'
    docx = hv_mod.render(c, lang, outdir / f'{base}.docx', base_dir=candidato.parent)  # type: ignore[arg-type]
    typer.echo(f'DOCX: {docx}')
    if pdf:
        p = exportar.docx_a_pdf(docx)
        n = exportar.paginas(p)
        typer.echo(f'PDF:  {p} ({n} página{"s" if n != 1 else ""})')
        if n > 1:
            typer.echo('⚠ Más de una página: recorta funciones o referencias.')


@app.command()
@_errores
def ats(
    pdf: Path,
    rubro: Annotated[
        str | None, typer.Option(help='Ficha en rubros/, ej. operativo-transporte')
    ] = None,
    lang: Lang = 'es',
    oferta: Annotated[Path | None, typer.Option(help='Texto de la oferta (.txt)')] = None,
    docx: Annotated[Path | None, typer.Option(help='DOCX fuente, para contar tablas')] = None,
) -> None:
    """Revisa la HV como la leería un ATS."""
    if not pdf.exists():
        raise FileNotFoundError(2, 'No existe', str(pdf))
    if rubro and not (ats_mod.RUBROS_DIR / f'{rubro}.md').exists():
        opciones = ', '.join(sorted(f.stem for f in ats_mod.RUBROS_DIR.glob('*.md')))
        raise ValueError(f'no hay ficha de rubro «{rubro}». Opciones: {opciones}')
    kws = ats_mod.palabras_clave_rubro(rubro, _lang(lang)) if rubro else []  # type: ignore[arg-type]
    texto_oferta = oferta.read_text(encoding='utf-8') if oferta else None
    inf = ats_mod.revisar(pdf, keywords=kws, oferta=texto_oferta, docx=docx)
    typer.echo(inf.resumen())


RegFile = Annotated[Path, typer.Option('--archivo', '-a', help='CSV del candidato')]


@registro_app.command('add')
@_errores
def registro_add(
    portal: str,
    cargo: str,
    url: str,
    archivo: RegFile,
    empresa: str = '',
    ciudad: str = '',
    salario: str = '',
    contrato: str = '',
    estado: str = 'guardada',
    notas: str = '',
) -> None:
    """Agrega una oferta (no duplica por URL)."""
    p = reg.Postulacion(
        portal=portal,
        cargo=cargo,
        url=url,
        empresa=empresa,
        ciudad=ciudad,
        salario=salario,
        contrato=contrato,
        estado=estado,
        notas=notas,
    )
    typer.echo('Agregada.' if reg.agregar(archivo, p) else 'Ya estaba en el registro.')


@registro_app.command('set')
@_errores
def registro_set(
    url: str, estado: str, archivo: RegFile, notas: Annotated[str | None, typer.Option()] = None
) -> None:
    """Cambia el estado de una oferta: guardada, postulada, hdv_vista, finalista, ..."""
    if not reg.cambiar_estado(archivo, url, estado, notas):
        typer.echo('No encontré esa URL en el registro.')
        raise typer.Exit(1)
    typer.echo(f'Estado → {estado}')


@registro_app.command('list')
@_errores
def registro_list(archivo: RegFile, estado: Annotated[str | None, typer.Option()] = None) -> None:
    """Lista las ofertas, opcionalmente filtradas por estado."""
    filas = [f for f in reg.leer(archivo) if not estado or f.estado == estado]
    for f in filas:
        typer.echo(f'[{f.estado}] {f.cargo} · {f.empresa} · {f.salario} · {f.portal} · {f.url}')
    typer.echo(f'{len(filas)} oferta(s).')


if __name__ == '__main__':
    app()
