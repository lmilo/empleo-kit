# Workflow

```
intake ─► résumé ─► update profile ─► search ─► (approval) ─► apply ─► follow-up
```

| Step | What happens | Who decides |
|---|---|---|
| 0. Intake | `empleo-kit init "Name"` creates `datos/<slug>/candidato.yaml`. Agree on roles, trade family, location, contract types, minimum salary (and whether it may flex), boards and résumé language. | The person, in one batch of questions |
| 1. Résumé | Facts from the current CV go into the YAML; missing facts are asked; a one-page DOCX+PDF is rendered and checked with `empleo-kit ats`. | Agent proposes, person confirms facts |
| 2. Profile | The board profile is made to match the YAML; the PDF becomes the default document. | Person approves the changes |
| 3. Search | Polite-rate search, title filter, description reading, fit score; favourites + `postulaciones.csv`. | Agent |
| 4. Pick | Shortlist with salary, contract and fit. | Person: "prepare these" |
| 5. Apply | Screening answers from confirmed facts only; the agent stops before the final submit, the person sends it, then the agent verifies. | Agent prepares, person submits |
| 6. Follow-up | Read statuses on the board, update the registry. | Agent |

## With Claude Code
```bash
/plugin marketplace add lmilo/empleo-kit
/plugin install empleo-kit@empleo-kit
```
Then: "rebuild <name>'s résumé from Downloads and look for <role> jobs in <city>". The `empleo`
skill orchestrates the rest. Requires the Claude in Chrome extension with the candidate's board
session open.

## CLI only
See the Spanish version (`docs/es/flujo.md`) for the full command list; commands are the same.
