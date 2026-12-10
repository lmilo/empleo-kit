# Computrabajo (Colombia) — adaptador

Estado: **verificado** (2026-12-06, sesión real de candidato, Chrome + extensión).
Otros países usan el mismo sitio con otro subdominio (`mx.`, `pe.`, `ar.`, `cl.`, `ec.`): la
estructura debería ser igual, pero está **por verificar**.

## Sesión
- Portal público: `https://co.computrabajo.com`
- Área del candidato: `https://candidato.co.computrabajo.com` (otro subdominio: las acciones en
  lote que crucen de uno a otro pueden fallar por permisos de la extensión; sepáralas).

## Búsqueda
```
https://co.computrabajo.com/trabajo-de-<termino-con-guiones>-en-<departamento>?<filtros>&p=<n>
ej.: /trabajo-de-conductor-c2-en-antioquia?cont=5|6&p=2
```
| Filtro | Parámetro | Valores |
|---|---|---|
| Tipo de contrato | `cont` | `5` indefinido · `6` término fijo · `4` obra o labor (se combinan con `\|`) — verificado |
| Salario | `sal` | `6` = más de 2,5 M — verificado. Otros códigos: **por verificar** (clic en el filtro y leer la URL) |
| Página | `p` | 1, 2, … |

⚠ El filtro `sal` **excluye las ofertas sin salario visible** (muchas). Busca también sin él y
lee el salario en la descripción.

## Listado
- Tarjeta: `article.box_offer` con `data-id`; título y enlace en `h2 a`; empresa, ciudad y salario
  en la misma tarjeta.
- URL de la oferta: `/ofertas-de-trabajo/oferta-de-trabajo-de-<slug>-<ID32HEX>`.

## Detalle de la oferta
- Etiquetas: salario («$ 2.154.000,00 (Mensual)» o «A convenir»), contrato, jornada.
- La página trae plantillas ocultas con clase `.hide`: ignóralas al leer el texto.
- Barra derecha: botón **Aplicar** y, a su lado, el corazón de **favorito** (relleno = guardado).
  La altura cambia según la tarjeta de empresa; localízalo con `find` o una captura, no con
  coordenadas fijas.

## Favoritos y postulaciones
| Qué | URL |
|---|---|
| Favoritos | `candidato.co.computrabajo.com/candidate/favorite` (solo muestra ofertas activas) |
| Mis aplicaciones | `candidato.co.computrabajo.com/candidate/match/` — estados: Postulado, HdV vista, Finalista, Proceso finalizado |
| Preguntas de filtro | `/candidate/kq?oi=…` |
| Éxito | `/candidate/postapply?oi=…` con el texto «Te aplicaste correctamente» |

### Formulario de preguntas (`/candidate/kq`)
- Abiertas: `textarea[name="KillerQuestions[n].OpenQuestion"]` (máx. 500 caracteres).
- Cerradas: `input[type=radio][name="KillerQuestions[n].ClosedQuestion"]`, valor `0..k`; el texto
  está en su `<label>`. Clic en el label: `(r.closest('label')||r).click()`.
- Llenado fiable: `el.focus()` por JS y luego escribir con la herramienta de teclado; o el setter
  nativo `Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set` + eventos
  `input` y `change`.
- Enviar: botón «Enviar mi HdV».
- Sin preguntas: el clic en Aplicar puede ir directo a `postapply`.

## Perfil (`/candidate/cv/edit/`)
- Titular y resumen: `JobTitle`, `JobDescription` (≤ 500).
- Salario deseado: `MinimumSalary`. Información adicional: `AdditionalInfo`.
- Experiencia: `Position`, `CompanyName`, `Description` (el sitio puede cambiar mayúsculas del
  nombre de empresa).
- Movilidad: `DriveLicenses` (casillas; A2 = `2`, C2 = `7`, el resto **por verificar**),
  `CarDisponibility` (vehículo propio).
- Documentos adjuntos: sección «Documentos adjuntos» → ícono de lápiz → modal con radio de
  «documento por defecto», descarga y papelera (la papelera abre un modal propio de
  confirmación, no un `confirm()` del navegador).

## Ritmo y bloqueo
- ~900 `fetch` en pocos minutos → **403 Forbidden** para toda la navegación del candidato durante
  ~30 min. Con navegación en serie y pausas no se repitió.
- Si aparece el 403: parar, esperar 30–60 min, un único reintento.

## Pendiente por verificar
- Códigos de `sal` distintos de 6. Códigos de `DriveLicenses` distintos de A2/C2.
- Paginación máxima por búsqueda.
- Flujo de postulación con preguntas de selección múltiple (checkbox) o de video.
