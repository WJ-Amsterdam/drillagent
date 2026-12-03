# Aanbestedingsrecht Drill — VU Leergang

Nederlandstalige web app om te drillen op het studiemateriaal van de leergang
**Aanbestedingsrecht voor juristen** (VU Law Academy, najaar 2026, examen 11 januari 2027).

## Gebruik

Open `app/index.html` in een browser (een statische app; geen server nodig).

## Functionaliteit

- **15 colleges**, elk met **minimaal 100 meerkeuzevragen** (in totaal 1.638 vragen), elk met een
  toelichting bij het juiste antwoord.
- Drill-modi: per college, alle colleges door elkaar, alleen foute/onbeantwoorde vragen,
  en een examen-simulatie van 30 willekeurige vragen.
- Directe feedback met toelichting na elk antwoord.
- Voortgang (goed/fout per vraag) wordt lokaal opgeslagen in `localStorage` en getoond
  per college op het startscherm.

## Structuur

- `app/` — de web app (`index.html`, `style.css`, `app.js`, gegenereerde `questions.js`)
- `data/college_*.py` — feitelijke basis per college (term, definitie, bron, bewering)
- `tools/gen.py` — genereert `app/questions.js` uit `data/`

## Nieuwe stof toevoegen

Voeg feiten toe aan `data/college_N.py` (of een nieuw college) en draai:

```bash
python3 tools/gen.py
```

Daarmee worden automatisch nieuwe vragen gegenereerd zodra de kennisbank
`aanbestedingsrecht-vu-leergang` wordt aangevuld.
