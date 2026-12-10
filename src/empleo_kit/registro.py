"""Registro de postulaciones en CSV: qué se guardó, a qué se postuló y cómo va.

Un CSV y no una base de datos: se abre en Excel o Google Sheets, y el
candidato lo puede leer sin instalar nada.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, fields
from datetime import date
from pathlib import Path
from typing import Literal, get_args

Estado = Literal[
    'guardada',
    'postulada',
    'hdv_vista',
    'finalista',
    'entrevista',
    'descartada',
    'contratado',
    'proceso_finalizado',
]
ESTADOS: tuple[str, ...] = get_args(Estado)


@dataclass
class Postulacion:
    portal: str
    cargo: str
    url: str
    empresa: str = ''
    ciudad: str = ''
    salario: str = ''
    contrato: str = ''
    estado: str = 'guardada'
    fecha: str = ''
    notas: str = ''

    def __post_init__(self) -> None:
        if self.estado not in ESTADOS:
            raise ValueError(f'estado inválido: {self.estado}. Usa uno de {", ".join(ESTADOS)}')
        if not self.fecha:
            self.fecha = date.today().isoformat()


COLUMNAS = [f.name for f in fields(Postulacion)]


def leer(path: str | Path) -> list[Postulacion]:
    path = Path(path)
    if not path.exists():
        return []
    with path.open(newline='', encoding='utf-8') as fh:
        return [Postulacion(**{k: row.get(k, '') for k in COLUMNAS}) for row in csv.DictReader(fh)]


def escribir(path: str | Path, filas: list[Postulacion]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(asdict(f) for f in filas)


def agregar(path: str | Path, p: Postulacion) -> bool:
    """Agrega si la URL no estaba. Devuelve False si ya existía (no duplica)."""
    filas = leer(path)
    if any(f.url == p.url for f in filas):
        return False
    filas.append(p)
    escribir(path, filas)
    return True


def cambiar_estado(path: str | Path, url: str, estado: str, notas: str | None = None) -> bool:
    if estado not in ESTADOS:
        raise ValueError(f'estado inválido: {estado}')
    filas = leer(path)
    for f in filas:
        if f.url == url:
            f.estado = estado
            if notas is not None:
                f.notas = notas
            escribir(path, filas)
            return True
    return False
