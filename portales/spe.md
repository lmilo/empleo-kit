# Servicio Público de Empleo (SPE) — Buscador de Empleo — adaptador

Estado: **por verificar**. El 2026-12-09 el buscador cargó, pero no devolvió resultados para
«conductor» después de 2 intentos (Enter y botón de buscar). Puede ser una caída temporal: hay
que reintentarlo otro día.

## Qué es
- `https://buscadordeempleo.gov.co/#/home`: una SPA, con rutas `#/...`, que **agrega** vacantes
  de los prestadores autorizados (cajas de compensación como Comfama o Comfenalco, agencias
  públicas y privadas).
- Cada resultado tiene un botón **«Ir a la Oferta»** que lleva a la página del prestador donde
  está publicada. **La postulación ocurre en el sitio del prestador**, que normalmente pide
  tener la hoja de vida registrada en el SPE o en ese prestador.

## Búsqueda (UI vista, resultados por verificar)
- Caja «Buscar empleo»: palabras clave o código de la oferta. El sitio recomienda **escribir sin
  tildes**.
- Filtros (desplegables): Rango salarial, Prestador, Teletrabajo, Tipo de contrato, Nivel de
  estudios, Fecha de publicación, Meses de experiencia; además, «Plaza de prácticas» e
  «Hidrocarburos».
- Mapa por departamento: un clic en el departamento filtra por él.
- La URL no cambia con la búsqueda: los filtros se aplican desde la UI.

## Postulación — por verificar (depende del prestador)
- Documentar aquí, por prestador, el flujo de los más usados (Comfama, Comfenalco Antioquia,
  agencias de la Alcaldía).

## Pendiente por verificar
- Que el buscador devuelva resultados y su estructura (tarjeta, código de la oferta, enlace).
- Paginación y límites. Flujo en los prestadores principales.
