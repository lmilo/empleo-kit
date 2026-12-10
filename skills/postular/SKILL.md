---
name: postular
description: Applies to the job offers the person approved (a shortlist approved in block, e.g. "postula a las 10" or "a todas menos la de turismo") on Computrabajo or another supported board, answering screening/killer questions only with confirmed facts from candidato.yaml, verifying each submission and updating postulaciones.csv. Use for "postula", "aplica a estas ofertas", "envía la hoja de vida".
---

# postular — approved list → verified applications

Only offers the person named or approved in this conversation. "Postula a todas menos X" is a
valid approval; anything ambiguous → ask.

## Before the first submit
1. Open each approved offer once (serially) and reach the screening form without submitting.
   Collect every question across all offers.
2. Classify each question:
   - **answerable** from `candidato.yaml` (`respuestas_confirmadas`, licencias, experiencia, contacto);
   - **unknown** (sizes, shift acceptance, residence zone, specific experience, prior work at
     that company...). Ask all unknowns **in one batch**, then save the answers to
     `respuestas_confirmadas` so the next run doesn't ask again.
3. Never guess to unblock a submission. If an option must be picked without a confirmed fact
   (e.g. "¿En qué municipio?" with Itagüí / Caldas / Ambos), ask; if the person already said
   "decide tú", pick the option that doesn't exclude them and disclose it afterwards.

## Apply, one offer at a time
Pace: serial, never parallel; pause 1–2 s between page loads and longer between submissions. On a
403, a CAPTCHA or an unexpected login wall, stop and report (see `docs/en/ethics.md` rule 4).
Never solve or evade a CAPTCHA. If the board's terms forbid automated applications, stop and
hand the filled-in offer to the person to submit.
1. Navigate to the offer, click Apply (see `portales/<board>.md` for the button and form).
2. Fill open questions: focus the textarea via JS, then type with the computer tool (or native
   setter + input/change events). Short, factual, first person, no extras that aren't confirmed
   — e.g. don't write "WhatsApp" for a phone unless confirmed.
3. Closed questions: click the option's `<label>` (radio inputs are often hidden).
4. Read back all values via JS before submitting. Submit.
5. Verify the success page (Computrabajo: `/candidate/postapply` with "Te aplicaste
   correctamente"). On failure, stop and report — don't retry blindly.
6. `empleo-kit registro set <url> postulada -a datos/<slug>/postulaciones.csv`.

## After the batch
Open the board's applications list and confirm every offer shows as applied ("Postulado").
Report: table of offers + status, the answers given (flag any chosen without a confirmed fact),
and what is still pending.
