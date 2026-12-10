---
name: actualizar-perfil
description: Updates the candidate's profile on a job board (Computrabajo by default, also Magneto, elempleo, SPE) so it matches candidato.yaml — headline, summary, salary expectation, experience entries, education, skills, mobility/licences — and uploads the new résumé PDF as the default document. Use for "actualiza el perfil de Computrabajo", "sube la hoja de vida", "deja el perfil al 100%".
---

# actualizar-perfil — board profile = candidato.yaml

Requires the person's explicit go-ahead to edit (it changes their public profile).
Read `portales/<board>.md` first: it lists the edit URLs and field names.

## Steps
1. Open the profile edit page in the person's Chrome (tab from `tabs_context_mcp`).
2. **Diff first.** Read every section (text only, never dump raw HTML: it carries cookies/query
   strings) and build a table: field · on board · in YAML · action. Show it to the person when
   anything would be removed (extra phones, old documents) and get a yes.
3. Edit section by section:
   - Text areas that are framework-controlled: set the value with the native setter and fire
     `input` + `change`, or focus the field via JS and type with the computer tool. Never press
     Ctrl+A unless the field has focus (it selects the whole page).
   - Respect field limits (e.g. Computrabajo `JobDescription` ≤ 500 chars).
   - Some fields normalise text (casing of company names) — accept it, note it.
4. Documents: upload the PDF from a path the browser can read (a scratch/upload folder, not
   `~/Descargas`). To replace a file with the same name, delete the old one first (in-page
   confirm, with the person's OK), then upload. Mark the new PDF as default.
5. Re-read the profile and verify every field against the YAML; report the completeness %.
