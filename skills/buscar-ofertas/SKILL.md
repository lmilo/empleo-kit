---
name: buscar-ofertas
description: Searches job boards (Computrabajo by default; Magneto, elempleo, Servicio Público de Empleo) for offers matching the candidate's preferences in candidato.yaml — location, contract type, salary, education, trade — at a polite request rate, scores each offer's fit, saves the best ones as favourites and in postulaciones.csv, and returns a shortlist for the person to approve. Use for "busca ofertas", "busca más ofertas de X", "guárdalas en favoritos".
---

# buscar-ofertas — polite search → ranked shortlist

## Inputs
`datos/<slug>/candidato.yaml` → `preferencias` (cargos, ubicacion, contratos, salario_minimo,
salario_flexible, educacion_minima, portales) and `rubros/<family>.md` (search terms).
Read `portales/<board>.md` for URL patterns and filter codes.

## Rate rules (hard)
- Navigate or fetch **in series**, 1–2 s between requests, ≤ ~100 requests per search run.
- Listing pages first; open an offer's description only if the title passes the filter.
- 403 / "Forbidden" / CAPTCHA / unusual login prompt → stop, report the offers found so far
  with links, propose a single retry in 30–60 min. Never work around it.

## Steps
1. For each board in `preferencias.portales` (default only `computrabajo`) and each search term:
   build the listing URL with location + contract filters. Do **not** use the board's salary
   filter alone: it drops offers with hidden salary. Run once with it and once without, or
   none and read salary from the description.
2. Collect cards: id, title, company, city, salary text, contract, URL. Dedupe by URL and by
   (company, title, city) — mass-transit companies repost the same role, and aggregators
   (Servicio Público de Empleo) relist Computrabajo offers: keep the original board's link.
3. Title filter: keep roles that match the trade; drop obvious mismatches (wrong licence
   category, different trade, internships when not wanted).
4. Open the survivors' descriptions (serially) and extract requirements: licence/certificates,
   years, education, shift, salary, contract, location constraints, special asks (English,
   own vehicle, residence zone). Delegate scoring of the collected texts to the
   `analista-ofertas` agent when there are more than ~10.
5. Score fit: hard requirements met (must), salary ≥ minimum (or within ~25 % below if
   `salario_flexible`), contract type, location preference order, then trade keywords.
6. Save the top offers as favourites on the board (one click each, verify the heart is filled)
   and in the registry:
   `empleo-kit registro add <portal> "<cargo>" <url> -a datos/<slug>/postulaciones.csv --empresa ... --salario ... --contrato ...`
7. Present the shortlist as a table: # · cargo · empresa · ciudad · salario · contrato · encaje
   (✔/⚠ with the reason) · link. Flag anything that needs a fact you don't have.

Do **not** apply here. Applying is `postular`, after the person approves the list.
