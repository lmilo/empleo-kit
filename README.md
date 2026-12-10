# empleo-kit

**[Leer en español](README.es.md)**

An ATS-ready résumé builder plus **assisted** job search and applications for Latin American job
boards. It ships as a Claude Code plugin with Python utilities.

- **Default board:** Computrabajo. Also supported: Magneto, elempleo and Colombia's Servicio
  Público de Empleo.
- **Any trade:** transport, logistics, sales, admin, healthcare, tech, construction, facility
  services and call center each have a profile. A profile carries the ATS keywords, search
  terms and common screening questions for that trade.
- **Human-approved:** a person approves the shortlist before anything is submitted. There are no
  bots, no CAPTCHA bypass and no invented facts.

It grew out of a real case: one driver's résumé, rebuilt so it passes ATS filters, plus 14
verified applications on Computrabajo in a single session. That session's lessons are encoded
in the skills.

Example résumés generated from a fictitious candidate: [ES (PDF)](ejemplos/conductor-c2/hv-es.pdf) · [EN (PDF)](ejemplos/conductor-c2/hv-en.pdf)

<img src="ejemplos/conductor-c2/hv-en.png" alt="Example résumé (English)" width="380"> <img src="ejemplos/conductor-c2/hv-es.png" alt="Example résumé (Spanish)" width="380">

## How it works
1. **`candidato.yaml` is the single source of truth.** It holds the person's facts, preferences
   and *confirmed* screening answers.
2. **The Python CLI** turns that file into a one-page DOCX and PDF in Spanish or English. It then
   checks the result the way an ATS reads it: keyword coverage, page count, tables, readable
   contact details and sensitive data. It also keeps a CSV log of every application.
3. **The Claude Code plugin** orchestrates the rest in the candidate's own Chrome session:
   - update the board profile;
   - search at a polite rate and rank offers by fit;
   - save favourites and present a shortlist;
   - apply to the offers the person approved, answering screening questions only with confirmed
     facts;
   - verify each submission and follow up.

```
skills/      empleo (orchestrator) · hoja-de-vida · actualizar-perfil · buscar-ofertas · postular
agents/      analista-ofertas: scores offers without a browser
portales/    one adapter per board: URLs, filters, selectors, pitfalls; each item marked
             verified or "por verificar"
rubros/      9 trade profiles with ATS keywords in ES and EN
src/         Python: schema, résumé renderer, ATS check, registry, CLI
```

## Install
Requires [uv](https://docs.astral.sh/uv/), LibreOffice (`soffice`) and poppler-utils (`pdftotext`, `pdfinfo`).

```bash
# Claude Code plugin
/plugin marketplace add lmilo/empleo-kit
/plugin install empleo-kit@empleo-kit

# CLI
git clone https://github.com/lmilo/empleo-kit && cd empleo-kit && uv sync
uv run empleo-kit init "Ana Pérez"                       # → datos/ana-perez/candidato.yaml (git-ignored)
uv run empleo-kit hv datos/ana-perez/candidato.yaml --lang en
uv run empleo-kit ats "datos/ana-perez/hv/HV Ana Pérez - EN.pdf" --rubro administrativo --lang en
```

Then ask Claude something like: *"Rebuild Ana's résumé from Downloads and find admin assistant
jobs in Medellín, permanent contract, at least 2.5M COP."* For browsing it needs the
**Claude in Chrome** extension, with the candidate logged in to the board.

## Rules
Read [docs/en/ethics.md](docs/en/ethics.md):
- truth only;
- human approval for every change;
- privacy;
- a polite request rate;
- respect for each board's terms.

Real candidate data stays in `datos/`, which git ignores, and a test enforces it.

## Docs
- [Workflow](docs/en/workflow.md)
- [Adding a job board](docs/en/adding-a-portal.md)
- Spanish docs live in [`docs/es/`](docs/es/).

## Contributing
Adapters improve with use. When you confirm a «por verificar» item on a real run, update the
adapter and open a PR. Never include candidate data in a PR.

MIT © 2026 lmilo
