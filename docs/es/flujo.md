# Flujo de trabajo

```
intake ─► hoja-de-vida ─► actualizar-perfil ─► buscar-ofertas ─► (aprobación) ─► postular ─► seguimiento
```

| Paso | Qué pasa | Quién decide |
|---|---|---|
| 0. Intake | `empleo-kit init "Nombre"` crea `datos/<slug>/candidato.yaml`. Se acuerdan cargos, rubro, zona, contratos, salario mínimo (y si es flexible), portales e idioma de la HV. | La persona, en una tanda de preguntas |
| 1. Hoja de vida | Se extraen los hechos de la HV actual al YAML; se pregunta lo que falta; se genera DOCX+PDF de 1 página y se revisa con `empleo-kit ats`. | El agente propone, la persona confirma datos |
| 2. Perfil | El perfil del portal se iguala al YAML y el PDF queda como documento por defecto. | La persona aprueba los cambios |
| 3. Búsqueda | Búsqueda con ritmo amable; filtro por título, lectura de descripciones, puntaje de encaje; favoritos + `postulaciones.csv`. | El agente |
| 4. Elección | Se presenta la lista corta con salario, contrato y encaje. | La persona: «prepara estas» |
| 5. Postulación | Preguntas de filtro con datos confirmados; el agente se detiene antes del envío final, la persona lo pulsa y luego el agente verifica. | El agente prepara, la persona envía |
| 6. Seguimiento | Se leen los estados en el portal y se actualiza el registro. | El agente |

## Uso con Claude Code
```bash
/plugin marketplace add lmilo/empleo-kit
/plugin install empleo-kit@empleo-kit
```
Luego: «organiza la hoja de vida de <nombre> que está en Descargas y busca ofertas de <cargo>
en <ciudad>». La skill `empleo` orquesta el resto. Hace falta la extensión Claude in Chrome con la
sesión del candidato abierta en el portal.

## Uso de la CLI sola
```bash
uv sync
uv run empleo-kit init "Ana Pérez"
uv run empleo-kit validar datos/ana-perez/candidato.yaml --lang en
uv run empleo-kit hv datos/ana-perez/candidato.yaml --lang es
uv run empleo-kit ats "datos/ana-perez/hv/HV Ana Pérez - ES.pdf" --rubro administrativo
uv run empleo-kit registro add computrabajo "Auxiliar contable" https://... -a datos/ana-perez/postulaciones.csv
uv run empleo-kit registro list -a datos/ana-perez/postulaciones.csv
```
