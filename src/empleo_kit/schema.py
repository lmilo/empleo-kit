"""Modelo del candidato: la fuente única de verdad (`candidato.yaml`).

Todo lo que el agente escriba en una hoja de vida, un perfil de portal o una
pregunta de filtro debe salir de aquí. Lo que no esté aquí no se afirma.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

Lang = Literal['es', 'en']
# Texto simple (se asume español) o traducido: {es: ..., en: ...}
Txt = str | dict[Lang, str]

Contrato = Literal['indefinido', 'fijo', 'obra_labor', 'prestacion_servicios', 'aprendizaje']

_YM = re.compile(r'^\d{4}-(0[1-9]|1[0-2])$')


def txt(value: Txt | None, lang: Lang) -> str:
    """Devuelve el texto en `lang`; si falta, cae al español."""
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    return value.get(lang) or value.get('es') or next(iter(value.values()), '')


def missing_lang(value: Txt | None, lang: Lang) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return lang != 'es'
    return not value.get(lang)


class _Base(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Contacto(_Base):
    nombre: str
    ciudad: str
    telefono: str
    correo: str
    linkedin: str | None = None


class Licencia(_Base):
    categoria: str = Field(description='Ej.: C2, B1, A2')
    desde: int | None = Field(None, description='Año de expedición, si se conoce')
    nota: Txt | None = None


class Experiencia(_Base):
    cargo: Txt
    empresa: str
    inicio: str | None = Field(None, description='AAAA-MM')
    fin: str | None = Field(None, description="AAAA-MM o 'actual'")
    duracion_texto: Txt | None = Field(None, description='Cuando no hay fechas: "19 meses"')
    funciones: list[Txt] = []

    @field_validator('inicio')
    @classmethod
    def _inicio(cls, v: str | None) -> str | None:
        if v is not None and not _YM.match(v):
            raise ValueError('inicio debe ser AAAA-MM')
        return v

    @field_validator('fin')
    @classmethod
    def _fin(cls, v: str | None) -> str | None:
        if v is not None and v != 'actual' and not _YM.match(v):
            raise ValueError("fin debe ser AAAA-MM o 'actual'")
        return v


class Educacion(_Base):
    titulo: Txt
    institucion: str
    anio: int | None = None


class Idioma(_Base):
    idioma: Txt
    nivel: Txt


class Referencia(_Base):
    tipo: Literal['laboral', 'personal']
    nombre: str
    telefono: str
    relacion: Txt | None = None


class Preferencias(_Base):
    rubro: str = Field(description='Nombre de la ficha en rubros/, ej. operativo-transporte')
    cargos: list[str] = Field(description='Términos de búsqueda, en orden de prioridad')
    ubicacion: list[str] = Field(description='Departamento/ciudades; la primera es la preferida')
    contratos: list[Contrato] = ['indefinido', 'fijo']
    salario_minimo: int | None = None
    salario_flexible: bool = Field(
        False, description='Si no hay ofertas, ¿se puede bajar un poco el mínimo?'
    )
    educacion_minima: str | None = None
    portales: list[str] = ['computrabajo']


class RespuestaConfirmada(_Base):
    """Un hecho que la persona confirmó para responder preguntas de filtro."""

    tema: str
    respuesta: str
    fecha: date | None = None


class Candidato(_Base):
    contacto: Contacto
    titular: Txt
    perfil: Txt
    foto: str | None = Field(None, description='Ruta relativa al YAML')
    competencias: list[Txt] = []
    licencias: list[Licencia] = []
    experiencia: list[Experiencia] = []
    educacion: list[Educacion] = []
    idiomas: list[Idioma] = []
    mostrar_referencias: bool = True
    referencias: list[Referencia] = []
    preferencias: Preferencias
    respuestas_confirmadas: list[RespuestaConfirmada] = []

    def traducciones_faltantes(self, lang: Lang) -> list[str]:
        """Campos sin versión en `lang` (se renderizarán en español)."""
        checks: list[tuple[str, Txt | None]] = [('titular', self.titular), ('perfil', self.perfil)]
        checks += [(f'competencias[{i}]', c) for i, c in enumerate(self.competencias)]
        for i, e in enumerate(self.experiencia):
            checks.append((f'experiencia[{i}].cargo', e.cargo))
            checks += [(f'experiencia[{i}].funciones[{j}]', f) for j, f in enumerate(e.funciones)]
        checks += [(f'educacion[{i}].titulo', e.titulo) for i, e in enumerate(self.educacion)]
        return [name for name, v in checks if missing_lang(v, lang)]


def cargar(path: str | Path) -> Candidato:
    data = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    return Candidato.model_validate(data)
