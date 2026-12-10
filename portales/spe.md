# Servicio Público de Empleo (SPE) — Buscador de Empleo — adaptador

Estado: **parcial**. Búsqueda, filtros y API se verificaron el 2026-12-09 sin sesión. La
postulación depende de cada prestador y está **por verificar**.

## ⚠ Entra siempre por `www`
- `https://www.buscadordeempleo.gov.co/#/home` ✔
- `https://buscadordeempleo.gov.co/` (sin `www`) carga la interfaz, pero **no muestra
  resultados**: llama a la API en `www.` y el navegador la bloquea por CORS
  (`MissingAllowOriginHeader`). Parece «caído» y no lo está.
- En la primera visita aparece un aviso contra estafas («el SPE no cobra por vacantes»), que
  tapa la página. Se cierra con «Cerrar»; es informativo.

## Qué es
Agrega vacantes de **prestadores autorizados**: Computrabajo, cajas de compensación (Comfama,
Comfandi…), alcaldías (Bello, Caldas, Envigado…) y agencias (Adecco, Acierta…). Muchas
ofertas de Computrabajo aparecen también aquí: **deduplica por título, empresa y municipio**
antes de presentar la lista corta.

## Búsqueda (verificado)
- En la UI: caja «Buscar empleo» y Enter. El sitio recomienda **escribir sin tildes**. Escribe
  solo cuando la página haya terminado de cargar: si no, el texto se pierde y la búsqueda sale
  vacía.
- La URL de la página no cambia (SPA con `#/home`). La búsqueda llama a la API, que también se
  puede leer desde la misma página con `fetch` (en serie, sin barrer páginas a lo loco):
```
GET https://www.buscadordeempleo.gov.co/backbue/v1//vacantes/resultados
    ?page=1&BUSQUEDA=conductor&TIPO_CONTRATO=Término+indefinido&DEPARTAMENTO=ANTIOQUIA
```
| Parámetro | Valores (verificado) |
|---|---|
| `BUSQUEDA` | texto libre o código de la vacante |
| `TIPO_CONTRATO` | `Término indefinido`, `Término fijo`, `Temporal`, `Prestación de servicios`, `Por obra o labor`, `Otro` |
| `DEPARTAMENTO` | en mayúsculas: `ANTIOQUIA` (es lo que manda el clic en el mapa) |
| `page` | 1…`totalPages` (50 resultados por página) |
| Otros filtros | rango salarial, prestador, teletrabajo, nivel de estudios, fecha de publicación, meses de experiencia: sus valores salen de `GET /backbue/v1//filters` (`filters.rangoSalarial`, `prestador`, `tipoContrato`, `nivelDeEstudios`). Sus nombres de parámetro están **por verificar** (aplica el filtro en la UI y mira la petición) |

- Respuesta: `{resultados[], totalPages, currentPage, total_registros, total, …}`.
- Cada vacante trae: `CODIGO_VACANTE`, `TITULO_VACANTE`, `DESCRIPCION_VACANTE`, `CARGO`,
  `NIVEL_ESTUDIOS`, `RANGO_SALARIAL` (franjas: «$1.500.001 - $2.000.000», «A Convenir»),
  `DEPARTAMENTO`, `MUNICIPIO`, `TIPO_CONTRATO`, `CANTIDAD_VACANTES`, `MESES_EXPERIENCIA_CARGO`,
  `FECHA_PUBLICACION`, `FECHA_VENCIMIENTO`, `TELETRABAJO`, `DISCAPACIDAD`, `PLAZA_PRACTICA`,
  `HIDROCARBUROS` y `DETALLES_PRESTADOR` = `{NOMBRE_PRESTADOR, URL_DETALLE_VACANTE}`.
- El texto puede venir con tildes mal codificadas («vehÃ­culo»): normalízalo al leerlo.
- Ejemplo real: «conductor» + término indefinido + Antioquia = 613 vacantes en 13 páginas.

## Postulación — por verificar (depende del prestador)
- «Ir a la oferta» es un `span` con un manejador JS que abre `URL_DETALLE_VACANTE` en una
  pestaña nueva. Usa directamente `URL_DETALLE_VACANTE` desde la API.
- Si el prestador es **COMPUTRABAJO**, postula por Computrabajo (`portales/computrabajo.md`).
- Los demás llevan a `personas.serviciodeempleo.gov.co` o al sitio del prestador, que suelen
  pedir la hoja de vida registrada en el SPE. Documenta aquí el flujo de cada prestador la
  primera vez que se use.

## Ritmo
- Sin bloqueos en la exploración (unas 10 peticiones). Aplica el ritmo general.

## Pendiente por verificar
- Nombres de parámetro de los demás filtros. Flujo de postulación en
  `personas.serviciodeempleo.gov.co` y en los prestadores más comunes (Comfama, Comfenalco
  Antioquia, alcaldías).
