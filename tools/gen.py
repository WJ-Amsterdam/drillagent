import json, os, random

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

def load_facts(college):
    path = os.path.join(DATA, f"college_{college}.py")
    ns = {}
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), path, "exec"), ns)
    return ns["FACTS"]

def make_questions(num, facts, rng):
    qs = []
    n = len(facts)
    for i, (term, definitie, bron, bewering) in enumerate(facts):
        others = [f for j, f in enumerate(facts) if j != i]
        d3 = rng.sample(others, 3)
        # 1. Definitievraag
        qs.append((
            f"Wat verstaat men in het aanbestedingsrecht onder '{term}'?",
            definitie, [f[1] for f in d3],
            f"Bron: college {num}. '{term}' is: {definitie}",
        ))
        # 2. Bronvraag
        b3 = rng.sample(others, 3)
        qs.append((
            f"Welke wet- en regelgeving, uitspraak of bron hoort bij '{term}'?",
            bron, [f[2] for f in b3],
            f"Bron: college {num}. Bij '{term}' hoort: {bron}",
        ))
        # 3. Beweringsvraag
        w3 = rng.sample(others, 3)
        qs.append((
            f"Welke bewering over '{term}' is JUIST?",
            bewering, [f[3] for f in w3],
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
