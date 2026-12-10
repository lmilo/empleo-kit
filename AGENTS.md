# empleo-kit — guía para agentes (AGENTS.md)

Plugin de Claude Code (`skills/`, `agents/`, `.claude-plugin/`) + paquete Python (`src/empleo_kit`).

- Comandos: `uv sync` · `uv run pytest` · `uv run ruff check . && uv run ruff format --check .` ·
  `uv run empleo-kit --help`.
- Fuente de verdad del candidato: `candidato.yaml` (esquema en `src/empleo_kit/schema.py`,
  ejemplo ficticio en `plantillas/`). Datos reales SOLO en `datos/` (ignorado; hay un test).
- Reglas de conducta: `docs/es/etica.md`. Son obligatorias para cualquier cambio en las skills.
- Idiomas: skills en inglés; adaptadores (`portales/`) y fichas (`rubros/`) en español con
  palabras clave EN; docs en `docs/es` y `docs/en` (mantener ambas en paridad); README.md (EN) y
  README.es.md.
- Fichas de rubro: la sección `## Palabras clave ATS · ATS keywords` con líneas `- es:` y `- en:`
  es parseada por `ats.py`; no cambiar ese formato sin actualizar el parser y el test.
- Si cambias la plantilla de HV, regenera `ejemplos/conductor-c2/` y revisa que siga en 1 página.
- Commits en español, imperativo.
