# Adding a job board

1. Copy `portales/_plantilla.md` to `portales/<board>.md` (adapters are written in Spanish; keep
   field names and URLs verbatim).
2. Explore **read-only** and slowly (≤ 20 pages):
   - apply each filter in the UI and record how the URL changes (or that it doesn't: AJAX filters);
   - find the card selector, the link and the offer URL pattern;
   - do **not** apply or create accounts while exploring.
3. Mark every item `verificado` (with date) or `por verificar`.
4. On the first real application, document the form, screening questions, exact success text
   and the applications list with its statuses.
5. Open a PR with what you verified. No candidate data in the PR.
