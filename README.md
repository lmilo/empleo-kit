# empleo-kit

**[Leer en español](README.es.md)**

An ATS-ready résumé builder plus **assisted** job search and applications for Latin American job
boards. It ships as a Claude Code plugin with Python utilities.

- **Default board:** Computrabajo. Also supported: Magneto, elempleo and Colombia's Servicio
  Público de Empleo.
- **Any trade:** transport, logistics, sales, admin, healthcare, tech, construction, facility
  services and call center each have a profile. A profile carries the ATS keywords, search
  terms and common screening questions for that trade.
- **Human-approved:** the agent prepares each application and the person presses the final submit. There are no
  bots, no CAPTCHA bypass and no invented facts.

It started from a common problem in blue-collar and operational hiring: résumés built with
tables, photos and personal data that ATS filters read out of order or reject. The lessons from
using it on real job boards are encoded in the skills and in each board's adapter.

## Before and after
Both résumés belong to the same **fictitious** candidate. The checker is the CLI's own
(`empleo-kit ats … --rubro operativo-transporte`).

| Before (typical résumé) | After (empleo-kit, ES) |
|---|---|
| <img src="ejemplos/conductor-c2/antes-es.png" alt="Before: two columns in a table, photo, ID number" width="360"> | <img src="ejemplos/conductor-c2/hv-es.png" alt="After: one page, single column, ATS-readable" width="360"> |
| 2 pages · 1 table · 50 % keywords · 4 warnings (ID number, marital status, date of birth, family references) | 1 page · 0 tables · 90 % keywords · no warnings |

Files: [before (PDF)](ejemplos/conductor-c2/antes-es.pdf) · after: [ES (PDF)](ejemplos/conductor-c2/hv-es.pdf) · [EN (PDF)](ejemplos/conductor-c2/hv-en.pdf)

<img src="ejemplos/conductor-c2/hv-en.png" alt="Example résumé (English)" width="380">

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
   - prepare the applications the person picked, answering screening questions only with
     confirmed facts, and stop before the final submit;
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

## Responsible use
empleo-kit works **for one person, in their own account**. It is not a mass-application tool.
- **You stay in control.** Nothing is edited or uploaded without the person's yes. Applications
  are prepared one by one and **you press the final submit**; there is no bulk mode. Each
  submission is then checked on the board.
- **Check each board's terms.** Some boards restrict automated or assisted actions. You are
  responsible for complying: where a board forbids it, use empleo-kit only for search and the
  résumé, and submit by hand.
- **Slow and serial.** One request at a time, 1–2 s apart, about 100 per search at most. On a 403
  or a CAPTCHA it stops and waits; it never solves or evades CAPTCHAs, creates accounts or types
  passwords.
- **No invented facts** in the résumé or in screening answers, and no real personal data in the
  repository (`datos/` is git-ignored and a test enforces it).
- Not for spam, for applying on behalf of people who did not ask, or for scraping boards at scale.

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
