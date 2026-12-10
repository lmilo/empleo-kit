# Magneto (Colombia) — adaptador

Estado: **parcial**. La búsqueda y los filtros se verificaron el 2026-12-09 sin iniciar sesión.
La postulación y el perfil están **por verificar**: hacen falta cuenta y sesión.

## Sesión
- Portal: `https://www.magneto365.com/co`. `/co/empleos` redirige a `/co/trabajos/buscar`.
- Se puede buscar sin sesión. Para postular hace falta cuenta («Iniciar sesión» / «Crear cuenta»):
  la crea la persona; el agente no crea cuentas.

## Búsqueda (verificado)
Los filtros van en la **ruta**, no en la consulta:
```
https://www.magneto365.com/co/trabajos/buscar/<loc>/<termino>/<filtro>?order=desc_relevance
ej.: /co/trabajos/buscar/loc-medellin-antioquia/conductor/contrato-termino-indefinido?order=desc_relevance
```
| Filtro | Segmento | Valores vistos |
|---|---|---|
| Ubicación | `loc-<ciudad>-<departamento>` | `loc-medellin-antioquia` (verificado; se elige en el autocompletado «Buscar por ubicación») |
| Término | `<termino>` | `conductor` (verificado) |
| Tipo de contrato | `contrato-<tipo>` | `contrato-termino-indefinido` (verificado). En la UI también hay: Por obra o labor, Prestación de servicios, Temporal, Término fijo, Aprendizaje y Pasantía; sus segmentos están **por verificar** |
| Orden | `?order=` | `desc_relevance` (verificado) |
| Otros | — | Sector laboral, Modalidad, Salario mínimo aceptado, Experiencia requerida, Fecha de publicación: **por verificar** |

## Listado (verificado)
- Tarjeta: el título es un `h2 > a[href*="/co/empleos/"]`, con clases `mg_job_card_desktop_…`
  (son clases generadas: usa el patrón del `href`, no la clase).
- URL de la oferta: `/co/empleos/<slug>-<id numérico>`, ej. `/co/empleos/conductor-1166263`.
- Cada tarjeta muestra la empresa, el tipo de contrato, el salario («Salario a convenir» o una
  cifra) y las ciudades. El detalle se abre en un panel a la derecha, con los botones
  «Aplicar», «Guardar», «Compartir» y «Reportar», y el bloque «Requisitos para aplicar a la
  vacante» (experiencia, estudios, salario, ciudades).

## Postulación — por verificar
- «Aplicar» pide sesión. Hay que documentar el formulario, las preguntas y el mensaje de éxito
  en el primer uso real.

## Perfil — por verificar

## Ritmo
- Sin bloqueos en la exploración (unas 6 páginas). Aplica el ritmo general: en serie, 1–2 s.

## Pendiente por verificar
- Segmentos de los demás tipos de contrato y filtros. Paginación (no hay enlaces «siguiente»
  en el DOM: probablemente es carga infinita o un parámetro).
- Flujo de postulación, favoritos («Guardar») y lista de postulaciones.
