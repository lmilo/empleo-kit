---
name: hoja-de-vida
description: Rebuilds a candidate's résumé (hoja de vida / CV) so it passes ATS filters and reads well to recruiters — extracts the facts from an existing DOCX/PDF into candidato.yaml, asks only for what is missing, renders a one-page DOCX+PDF in Spanish and/or English, and checks it against the trade's ATS keywords and a specific job offer. Use for "mejora mi hoja de vida", "hazla más atractiva", "que pase los filtros", "HV en inglés", or résumé tailoring for an offer.
---

# hoja-de-vida — résumé to ATS-ready PDF

CLI: `uv run --project ${CLAUDE_PLUGIN_ROOT} empleo-kit <cmd>`. Work in `datos/<slug>/`.

## 1. Extract (read-only on the original)
- DOCX: unzip to a scratch dir and read `word/document.xml` text, or `pandoc -t plain` if present.
  Photo: `word/media/image*.jpeg` → copy next to the YAML as `foto.jpg` (ask whether to keep it;
  in Colombia a photo is common and accepted).
- PDF: `pdftotext -layout`.
- Map every fact into `candidato.yaml` (see `plantillas/candidato.example.yaml` for the shape).

## 2. Clean and ask
Drop: ID number, date of birth, marital status, home address, family references, jobs shorter
than ~2 months that add nothing. Keep city + one phone + email.

Build the list of unknowns and ask them **in one batch**: dates the person does not remember
(offer `duracion_texto` instead of inventing months), licence category and **year issued**,
vehicle/tool types, certificates and expiry, which phone is current, languages and level.
Write confirmed facts into the YAML; screening-relevant ones also into `respuestas_confirmadas`.

## 3. Write
- `titular`: target role + strongest hard qualifier ("Operador de bus y conductor | Licencia C2").
- `perfil`: 3–5 lines, years of experience, what they operate/do, 2–3 ATS keywords from
  `rubros/<family>.md`, soft skills last. No first-person fluff, no claims without evidence.
- `competencias`: 6–8 bullets, keywords recruiters search for. Licences go in `licencias`.
- `experiencia`: reverse chronological; 1–2 bullets of *what they did*, using the trade's verbs.
- For English, fill `en:` for every text; `empleo-kit validar <yaml> --lang en` lists gaps.

## 4. Render and check
```bash
empleo-kit hv datos/<slug>/candidato.yaml --lang es
empleo-kit hv datos/<slug>/candidato.yaml --lang en          # if requested
empleo-kit ats "datos/<slug>/hv/HV <Name> - ES.pdf" --rubro <family> \
  --docx "datos/<slug>/hv/HV <Name> - ES.docx" [--oferta oferta.txt]
pdftoppm -jpeg -r 80 "<pdf>" /tmp/<scratch>/page   # then LOOK at the image
```
Must be: 1 page for operational roles (2 max for professionals), no tables, contact detected,
no sensitive-data alerts. Missing keywords are only added if they are **true**.

## 5. Deliver
Copy the final DOCX and PDF to where the person keeps documents (e.g. `~/Descargas`) with a
clear name: `HV <Full Name> - <Role>.pdf`. Never overwrite the original file.
Summarise what changed and why in 5–8 bullets; list anything you removed.
