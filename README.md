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

## MC-drill via script (skill: mc-question-driller)

`tools/mc_drill.py` automatiseert het drill-protocol op de voorgedefinieerde
meerkeuzevragen in `mc/` (JSON: `vraag`, `opties`, `correct`, `feedback`):

```bash
python3 tools/mc_drill.py --sync                   # sync eerst Drive-map MC, dan drill
python3 tools/mc_drill.py                          # kies een bestand uit mc/
python3 tools/mc_drill.py mc/college3_objectief_recht-MC.json
```

`--sync` roept `tools/drive_sync.py` aan: die leest via de Google Drive API de map
`Cursus_aanbestedingsrecht/MC` uit en kopieert alle `.json` naar `mc/`.
Authenticatie via environment variable `GOOGLE_DRIVE_TOKEN` (OAuth2 access token met
`drive.readonly` scope) of `GOOGLE_DRIVE_API_KEY`. Zonder credentials gebruikt het
script de lokale cache in `mc/`.

- Willekeurige volgorde; foute antwoorden worden opnieuw aangeboden tot ze goed zijn
- Antwoorden met A–D (of 1–4); `q` = stoppen
- Eindresultaat: % vragen bij de eerste keer goed; daarna kun je opnieuw beginnen

## Nieuwe stof toevoegen

Voeg feiten toe aan `data/college_N.py` (of een nieuw college) en draai:

```bash
python3 tools/gen.py
```

Daarmee worden automatisch nieuwe vragen gegenereerd zodra de kennisbank
`aanbestedingsrecht-vu-leergang` wordt aangevuld.
