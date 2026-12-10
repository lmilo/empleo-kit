# empleo-kit

**[Read in English](README.md)**

Generador de hojas de vida que pasan los filtros ATS, con búsqueda y postulación **asistida** en
portales de empleo de Latinoamérica. Viene como plugin de Claude Code más utilidades en Python.

- **Portal por defecto:** Computrabajo. También Magneto, elempleo y el Servicio Público de Empleo.
- **Cualquier rubro:** transporte, logística, ventas, administrativo, salud, tecnología,
  construcción, servicios generales y call center. Cada uno tiene su ficha, con palabras clave
  ATS, términos de búsqueda y preguntas de filtro frecuentes.
- **Con aprobación humana:** la persona aprueba la lista corta antes de cualquier envío. Sin
  bots, sin saltar CAPTCHAs y sin datos inventados.

Nació de un caso real: la hoja de vida de un conductor rehecha para pasar los filtros ATS y 14
postulaciones verificadas en Computrabajo en una sola sesión. Las lecciones de esa sesión quedaron
escritas en las skills.

Ejemplos generados a partir de un candidato ficticio: [HV en español](ejemplos/conductor-c2/hv-es.pdf) ·
[HV en inglés](ejemplos/conductor-c2/hv-en.pdf).

<img src="ejemplos/conductor-c2/hv-es.png" alt="HV de ejemplo (español)" width="380"> <img src="ejemplos/conductor-c2/hv-en.png" alt="HV de ejemplo (inglés)" width="380">

## Cómo funciona
1. **`candidato.yaml` es la fuente única.** Guarda los hechos de la persona, sus preferencias y
   las respuestas de filtro *confirmadas*.
2. **La CLI en Python** genera la hoja de vida en DOCX y PDF, de 1 página, en español o en inglés.
   Luego la revisa como la leería un ATS: cobertura de palabras clave, número de páginas, tablas,
   contacto legible y datos sensibles. También lleva el registro de postulaciones en CSV.
3. **El plugin de Claude Code** orquesta el resto con la sesión del candidato en su Chrome:
   - actualiza el perfil del portal;
   - busca a un ritmo prudente y ordena las ofertas por encaje;
   - guarda favoritos y presenta una lista corta;
   - postula a las ofertas que la persona aprobó, respondiendo las preguntas de filtro solo con
     datos confirmados;
   - verifica cada envío y hace el seguimiento.

```
skills/      empleo (orquestador) · hoja-de-vida · actualizar-perfil · buscar-ofertas · postular
agents/      analista-ofertas: puntúa ofertas sin navegador
portales/    un adaptador por portal: URLs, filtros, selectores y trampas; cada dato marcado como
             verificado o «por verificar»
rubros/      9 fichas por familia de cargos, con palabras clave ES/EN
src/         Python: esquema, render de la HV, chequeo ATS, registro y CLI
```

## Instalación
Requisitos: [uv](https://docs.astral.sh/uv/), LibreOffice (`soffice`) y poppler-utils (`pdftotext`, `pdfinfo`).

```bash
# Plugin de Claude Code
/plugin marketplace add lmilo/empleo-kit
/plugin install empleo-kit@empleo-kit

# CLI
git clone https://github.com/lmilo/empleo-kit && cd empleo-kit && uv sync
uv run empleo-kit init "Ana Pérez"                       # → datos/ana-perez/candidato.yaml (ignorado por git)
uv run empleo-kit hv datos/ana-perez/candidato.yaml --lang es
uv run empleo-kit ats "datos/ana-perez/hv/HV Ana Pérez - ES.pdf" --rubro administrativo
```

Luego pídele a Claude algo como: *«Organiza la hoja de vida de Ana que está en Descargas y busca
ofertas de auxiliar administrativa en Medellín, contrato indefinido, mínimo 2,5 M».* Para navegar
necesita la extensión **Claude in Chrome**, con la sesión del candidato abierta en el portal.

## Reglas
Lee [docs/es/etica.md](docs/es/etica.md):
- solo la verdad;
- aprobación humana para cada cambio;
- privacidad;
- un ritmo prudente de peticiones;
- respeto por los términos de cada portal.

Los datos reales van en `datos/`, que git ignora, y hay un test que lo garantiza.

## Documentación
- [Flujo](docs/es/flujo.md)
- [Agregar un portal](docs/es/agregar-portal.md)

## Contribuir
Los adaptadores mejoran con el uso. Cuando confirmes un dato «por verificar» en un uso real,
actualiza el adaptador y abre un PR. Nunca incluyas datos de candidatos en un PR.

MIT © 2026 lmilo
