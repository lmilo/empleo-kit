# elempleo.com (Colombia) — adaptador

Estado: **parcial**. La búsqueda por URL se verificó el 2026-12-09 sin iniciar sesión.
Los filtros funcionan por AJAX, sin cambiar la URL. Postulación y perfil: **por verificar**.

## Sesión
- Portal: `https://www.elempleo.com/co`. Se puede buscar sin sesión; para postular hace falta
  cuenta (la crea la persona).
- Banner de cookies con un único botón «Entiendo»: no lo aceptes por la persona. La búsqueda
  funciona igual con el banner abierto.

## Búsqueda (verificado)
```
https://www.elempleo.com/co/ofertas-empleo/trabajo-<termino>
https://www.elempleo.com/co/ofertas-empleo/<ciudad>/trabajo-<termino>
ej.: /co/ofertas-empleo/medellin/trabajo-conductor
```
- Otras ciudades vistas: `bogota`, `bogota-alrededores`. Hay páginas especiales:
  `/bogota/trabajo-desde-casa`, `/bogota/trabajo-sin-experiencia`, `/bogota/trabajo-medio-tiempo`.
- Filtros del panel izquierdo (no cambian la URL; se aplican con clic):
  - Salario, en millones: «Hasta $2», «Entre $2 - $4», «Entre $4 - $8» …, y
    «Salario confidencial» (son muchas: no lo excluyas sin pensarlo).
  - Ciudad: un `select2` de hasta 3 ciudades, `#select2-filter-cities`.
  - Tipo de contrato y fecha de publicación (`PublishDatesInfo`).
- Resultados por página: `select[name=ResultsByPage]`.

## Listado (verificado)
- Contenedor `.result-info`; enlace a la oferta: `a[href^="/co/ofertas-trabajo/"]`.
- URL de la oferta: `/co/ofertas-trabajo/<slug>-<id numérico>`.
- La tarjeta muestra título, empresa (a veces «Empresa confidencial»), antigüedad, salario,
  tipo de contrato, ciudad y modalidad. Cada tarjeta trae enlaces de compartir (WhatsApp,
  Facebook, X): ignóralos al recolectar enlaces.

## Postulación — por verificar
## Perfil — por verificar

## Ritmo
- Sin bloqueos en la exploración (unas 4 páginas).

## Pendiente por verificar
- Parámetros de paginación. Flujo de postulación, preguntas y mensaje de éxito.
- Lista de postulaciones del candidato.
