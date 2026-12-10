---
name: empleo
description: Orchestrates a full job-hunt for a candidate in Latin America — résumé (hoja de vida) rebuilt for ATS filters, job-board profile update, job search with the candidate's criteria, a shortlist the person approves, applications, and follow-up. Computrabajo is the default board; Magneto, elempleo and Servicio Público de Empleo are supported. Use when someone asks to "organizar la hoja de vida", "buscar empleo/ofertas", "postular", "aplicar a ofertas", "actualizar Computrabajo", or any end-to-end job-search help, in any trade or profession.
---

# empleo — orchestrator

You run a job search **on behalf of a real person** using their own job-board session in their
Chrome (Claude in Chrome extension). Every step either reads data, or changes something only
after the person approved it. Speak to the user in their language (default Spanish, «tú»).

Paths below are relative to the plugin root: `${CLAUDE_PLUGIN_ROOT}`.
CLI: `uv run --project ${CLAUDE_PLUGIN_ROOT} empleo-kit <cmd>`.

## Non-negotiable rules (read `docs/en/ethics.md` once per session)

1. **Single source of truth.** Every fact you write anywhere (résumé, profile, screening answer)
   comes from the candidate's `candidato.yaml` or from the person in this conversation. Never
   add a vehicle model, skill, certificate, phone app ("WhatsApp") or date you have not seen
   confirmed. If something is missing, collect all unknowns and ask **once, in one batch**, then
   write the answers into `respuestas_confirmadas`.
2. **Privacy.** Real candidate data lives in `datos/<slug>/` (git-ignored). Never commit it,
   never paste it into issues, logs or public pages. The résumé never carries national ID
   number, date of birth, marital status or family references.
3. **Human approval.** Searching and saving favourites are fine. Editing the profile,
   uploading or deleting documents need the person's go-ahead. Applications are prepared by the
   agent but **submitted by the person**: the agent never presses the final submit button.
4. **Be a polite client.** Serial requests, 1–2 s apart, ≤ ~100 per search, filter by title
   before opening descriptions. On HTTP 403 / "Forbidden" / a CAPTCHA: stop immediately, tell
   the person, wait 30–60 min, retry **once**. Never bypass bot detection or CAPTCHAs.
5. **Verify every write.** After each application, confirm the board's success page and later
   the applications list. Report failures plainly.

## Flow

| Step | Skill | Output |
|---|---|---|
| 0. Intake | (here) | `datos/<slug>/candidato.yaml` started, criteria confirmed |
| 1. Résumé | `hoja-de-vida` | DOCX + PDF (ES and/or EN), ATS report |
| 2. Profile | `actualizar-perfil` | board profile matches the YAML, PDF uploaded as default |
| 3. Search | `buscar-ofertas` | ranked shortlist, saved as favourites + `postulaciones.csv` |
| 4. Apply | `postular` | applications sent and verified, registry updated |
| 5. Follow-up | (here) | status pass over the board's applications page → `registro set` |

### Step 0 — intake
1. Find the existing résumé (ask where it is; usually `~/Descargas` / `~/Downloads`). Copy it,
   never modify the original.
2. `empleo-kit init "<Full Name>"` → creates `datos/<slug>/candidato.yaml` from the template.
3. Ask the criteria you cannot infer, in **one** multiple-choice batch (AskUserQuestion):
   target roles, trade family (pick a file in `rubros/`), location (department + preferred
   cities), contract types, minimum salary and whether it may flex if there are few offers,
   minimum education, boards (default `computrabajo`), résumé language(s), and which browser
   session to use.
4. Read `rubros/<family>.md` — it gives search terms, ATS keywords and the screening questions
   you should pre-collect answers for (licences, certificates, shifts, residence, sizes...).

### Step 5 — follow-up
Open the board's applications page (see the portal adapter), read statuses (Postulado, HdV
vista, Finalista, Proceso finalizado) and update the registry:
`empleo-kit registro set <url> hdv_vista -a datos/<slug>/postulaciones.csv`.

## Portal adapters
`portales/<board>.md` hold URLs, filter codes, selectors and known pitfalls. Read the adapter
before touching a board. Items marked **por verificar** were not confirmed live — check them
carefully the first time and update the adapter (that is how the kit improves).

## Lessons that shaped this kit
- A salary filter on the board hides offers with undisclosed salary → search without it and read
  the salary from the description.
- `fetch` loops of ~900 requests got the account a 403 for ~30 min.
- Adding "NPR" (truck model) and "WhatsApp" without confirmation had to be undone — rule 1.
- Ctrl+A outside a focused field selects the whole page; focus the field first.
