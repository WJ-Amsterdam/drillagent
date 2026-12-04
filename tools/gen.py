import json, os, random, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "app", "questions.js")

COLLEGES = [
    (1, "Inleiding; bronnen van aanbestedingsrecht", "31 augustus 2026", "prof. mr. Chris Jansen en mr. dr. Tim Robbe"),
    (2, "Wie zijn aanbestedingsplichtig? (subjectief recht)", "7 september 2026", "prof. mr. Elies Steyger"),
    (3, "Welke opdrachten moeten worden aanbesteed? (objectief recht)", "14 september 2026", "mr. Anke Stellingwerff Beintema"),
    (4, "Specificatie en bekendmaking", "21 september 2026", "mr. Babette Blaisse-Verkooijen en mr. Oscar van der Pol"),
    (5, "Welke aanbestedingsprocedures mogen worden toegepast?", "21 september 2026", "mr. dr. Sophie Prent"),
    (6, "Uitsluitingsgronden", "5 oktober 2026", "mr. Mariska Verseveld"),
    (7, "Geschiktheidseisen en selectiecriteria", "26 oktober 2026", "mr. Jørgen den Houting"),
    (8, "Gunningscriteria (deel 1)", "2 november 2026", "mr. Jantine Kok-Muller en mr. Diederik Wolters Rückert"),
    (9, "Gunningscriteria (deel 2)", "30 november 2026 (inhaalcollege)", "mr. Marieke de Vries en mr. Elisa Palm"),
    (10, "Communiceren en onderhandelen tijdens het proces", "16 november 2026", "mr. Arent van Wassenaer van Catwijck"),
    (11, "Capita selecta: rechtmatig vs doelmatig aanbesteden", "23 november 2026", "mr. Frederik Van Nouhuys"),
    (12, "Capita selecta: aanbesteding, mededinging en staatssteun", "30 november 2026", "mr. Yvonne Maasdam"),
    (13, "Rechtsbescherming en de Commissie van Aanbestedingsexperts", "7 december 2026", "mr. Job Velthuizen"),
    (14, "Wijzigingen van een overeenkomst na aanbesteding", "14 december 2026", "prof. mr. Chris Jansen"),
    (15, "Overheidsinkoop in een veranderende maatschappelijke/Europese context", "14 december 2026", "mr. dr. Sophie Prent en mr. Mariska Verseveld"),
]

# Plausibele verwisselingen van getallen (near-miss distractors)
NUM_SWAPS = {
    "15": ["20", "30", "10"], "20": ["15", "30"], "30": ["15", "20", "45"],
    "10": ["25", "50", "5"], "50": ["10", "25", "75"], "100": ["50", "200", "25"],
    "2": ["3", "4"], "3": ["2", "5"], "4": ["2", "5"], "5": ["3", "10"],
    "2014": ["2004", "2009", "2019"], "2016": ["2014", "2018"], "2022": ["2020", "2024"],
    "24": ["25", "23"], "25": ["24", "23"], "23": ["24", "25"],
    "57": ["58", "56"], "58": ["57", "59"], "67": ["66", "68"], "68": ["67", "69"],
    "72": ["71", "73"], "107": ["108", "106"], "108": ["107", "109"],
    "2.102": ["2.103", "2.104"], "2.103": ["2.102", "2.104"], "2.104": ["2.102", "2.103"],
    "2.116": ["2.117", "2.115"], "2.120": ["2.119", "2.121"],
    "1999": ["1998", "2000"], "2000": ["1999", "2001"], "2005": ["2004", "2006"],
    "2008": ["2007", "2009"], "2012": ["2011", "2013"], "2016": ["2015", "2017"],
    "2019": ["2018", "2020"], "2021": ["2020", "2022"], "2022": ["2021", "2023"],
    "2023": ["2022", "2024"], "2025": ["2024", "2026"],
}

NEGATIE_PAREN = [
    ("verplicht", "facultatief"), ("facultatief", "verplicht"),
    ("moet", "hoeft niet"), ("mag niet", "mag"), ("mag ", "moet "),
    ("altijd", "nooit"), ("nooit", "altijd"),
    ("toegestaan", "verboden"), ("verboden", "toegestaan"),
    ("dwingend", "facultatief"), ("kan ", "kan niet "), ("is geen", "is wel"),
    ("zonder", "met"), ("alleen", "ook"), ("minstens", "hooguit"),
]

INSTANTIE_SWAPS = [("HvJ", "HR"), ("HR", "HvJ"), ("Gerecht EU", "HvJ"), ("RL", "Aw"), ("Aw", "RL")]
DIRECTIEF_SWAPS = [("2014/24", "2014/25"), ("2014/25", "2014/23"), ("2014/23", "2014/24")]

STOPWOORDEN = set("de het een en van in op aan met voor zonder door bij tot is zijn was waren wordt worden moet mag kan niet wel ook als dan deze dit die dat onder over per jegens jegens".split())

def muteer_getal(tekst, rng):
    def repl(m):
        n = m.group(0)
        if n in NUM_SWAPS:
            return rng.choice(NUM_SWAPS[n])
        try:
            v = int(n)
            return str(v + 1 if v < 10 else v - 1)
        except ValueError:
            return n
    return re.sub(r"\d[\d.]*", repl, tekst, count=1)

def muteer_negatie(tekst, rng):
    for a, b in NEGATIE_PAREN:
        if a in tekst:
            return tekst.replace(a, b, 1)
    return None

def muteer_instantie(tekst, rng):
    opties = [b for a, b in INSTANTIE_SWAPS if a in tekst]
    if not opties:
        return None
    a = next(a for a, b in INSTANTIE_SWAPS if a in tekst)
    return tekst.replace(a, next(b for x, b in INSTANTIE_SWAPS if x == a), 1)

def muteer_richtlijn(tekst, rng):
    for a, b in DIRECTIEF_SWAPS:
        if a in tekst:
            return tekst.replace(a, b, 1)
    return None

def woorden(tekst):
    return set(w.lower().strip(".,;:()'\"") for w in tekst.split() if len(w) > 3)

def overlap(a, b):
    wa, wb = woorden(a), woorden(b)
    return len(wa & wb)

def load_facts(college):
    path = os.path.join(DATA, f"college_{college}.py")
    ns = {}
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), path, "exec"), ns)
    return ns["FACTS"]

def maak_plausibele_foute_bron(correct, facts, rng):
    wrongs = []
    for mut in (muteer_getal, muteer_richtlijn, muteer_instantie):
        w = mut(correct, rng)
        if w and w != correct and w not in wrongs:
            wrongs.append(w)
    if len(wrongs) < 3:
        for f in rng.sample(facts, 10):
            if f[2] != correct and f[2] not in wrongs:
                wrongs.append(f[2])
            if len(wrongs) == 3:
                break
    return wrongs[:3]

def maak_plausibele_foute_definitie(term, correct, facts, rng):
    scored = sorted(facts, key=lambda f: -overlap(term + " " + f[1], correct))
    wrongs = [f[1] for f in scored if f[1] != correct][:3]
    if len(wrongs) < 3:
        for f in rng.sample(facts, 10):
            if f[1] not in wrongs and f[1] != correct:
                wrongs.append(f[1])
            if len(wrongs) == 3:
                break
    return wrongs[:3]

def muteer_term(tekst, facts, rng):
    delen = tekst.split()
    woorden_lang = [w for i, w in enumerate(delen) if i > 0 and len(w) > 5 and w.lower().strip(".,;:()'\"") not in STOPWOORDEN]
    if not woorden_lang:
        return None
    t = rng.choice(woorden_lang)
    vervangers = [f[0] for f in facts if f[0].lower() not in tekst.lower()]
    if not vervangers:
        return None
    return tekst.replace(t, rng.choice(vervangers), 1)

def maak_plausibele_foute_bewering(correct, facts, rng):
    wrongs = []
    mutatoren = [muteer_negatie, muteer_getal, muteer_instantie, muteer_richtlijn]
    for mut in mutatoren:
        w = mut(correct, rng)
        if w and w != correct and w not in wrongs:
            wrongs.append(w)
    for _ in range(30):
        if len(wrongs) >= 3:
            break
        mut = rng.choice(mutatoren + [lambda t, r: muteer_term(t, facts, r)])
        w = mut(correct, rng)
        if w and w != correct and w not in wrongs:
            wrongs.append(w)
    i = 0
    while len(wrongs) < 3 and i < 50:
        i += 1
        w = muteer_term(correct, facts, rng)
        if w and w != correct and w not in wrongs:
            wrongs.append(w)
    if len(wrongs) < 3:
        wrongs.append("Onjuist: in tegendeel geldt dat " + correct[0].lower() + correct[1:])
    return wrongs[:3]

def make_questions(num, facts, rng):
    qs = []
    for term, definitie, bron, bewering in facts:
        qs.append((
            f"Wat verstaat men in het aanbestedingsrecht onder '{term}'?",
            definitie,
            maak_plausibele_foute_definitie(term, definitie, facts, rng),
            f"Bron: college {num}. '{term}' is: {definitie}",
        ))
        qs.append((
            f"Welke wet- en regelgeving, uitspraak of bron hoort bij '{term}'?",
            bron,
            maak_plausibele_foute_bron(bron, facts, rng),
            f"Bron: college {num}. Bij '{term}' hoort: {bron}",
        ))
        qs.append((
            f"Welke bewering over '{term}' is JUIST?",
            bewering,
            maak_plausibele_foute_bewering(bewering, facts, rng),
            f"Bron: college {num}. Juist is: {bewering}",
        ))
    return qs

def build():
    rng = random.Random(20261211)
    out = {"colleges": [], "questions": []}
    qid = 0
    for num, title, date, teacher in COLLEGES:
        facts = load_facts(num)
        qs = make_questions(num, facts, rng)
        if len(qs) < 100:
            raise SystemExit(f"College {num} heeft slechts {len(qs)} vragen (<100)")
        out["colleges"].append({"id": num, "titel": title, "datum": date, "docent": teacher})
        for q, correct, wrongs, expl in qs:
            assert len(wrongs) == 3, f"College {num}: foute Anzahl distractors bij: {q[:60]}"
            assert len(set([correct] + wrongs)) == 4, f"College {num}: dubbele opties bij: {q[:60]}"
            options = [correct] + list(wrongs)
            rng.shuffle(options)
            out["questions"].append({
                "id": qid, "college": num, "vraag": q,
                "opties": options, "antwoord": options.index(correct),
                "toelichting": expl,
            })
            qid += 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("window.VRAGEN_DATA = ")
        json.dump(out, f, ensure_ascii=False)
        f.write(";\n")
    per = {c["id"]: sum(1 for q in out["questions"] if q["college"] == c["id"]) for c in out["colleges"]}
    print("Totaal vragen:", len(out["questions"]))
    for k in sorted(per):
        print(f"  College {k}: {per[k]}")

if __name__ == "__main__":
    build()
