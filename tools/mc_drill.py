#!/usr/bin/env python3
"""mc-question-driller: geautomatiseerde drill op MC-vragen (JSON) uit de Drive-map
Cursus_aanbestedingsrecht/MC.

Gebruik:
    python3 tools/mc_drill.py                      # kies interactief een bestand uit mc/
    python3 tools/mc_drill.py mc/college3.json     # direct een bestand

Formaat per vraag: {"vraag": str, "opties": [4 str], "correct": str, "feedback": str}
Antwoorden: A/B/C/D (of 1-4). Typ 'q' om te stoppen.
"""
import json, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MC_DIR = os.path.join(ROOT, "mc")
LETTERS = "ABCD"


def list_mc_files():
    return sorted(f for f in os.listdir(MC_DIR) if f.endswith(".json"))


def kies_bestand(pad):
    if pad:
        return pad
    bestanden = list_mc_files()
    if not bestanden:
        sys.exit(f"Geen .json-bestanden gevonden in {MC_DIR}")
    print("Beschikbare MC-bestanden:")
    for i, f in enumerate(bestanden, 1):
        print(f"  {i}) {f}")
    while True:
        keuze = input("Kies een nummer (of 'q' om af te sluiten): ").strip()
        if keuze.lower() == "q":
            sys.exit(0)
        if keuze.isdigit() and 1 <= int(keuze) <= len(bestanden):
            return os.path.join(MC_DIR, bestanden[int(keuze) - 1])
        print("Ongeldige keuze.")


def laad_vragen(pad):
    with open(pad, encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, list) and data, "Bestand bevat geen lijst met vragen"
    for v in data:
        assert set(v) >= {"vraag", "opties", "correct", "feedback"}, f"Velden ontbreken in: {v.get('vraag', '?')[:40]}"
        assert isinstance(v["opties"], list) and len(v["opties"]) == 4, f"Niet exact 4 opties bij: {v['vraag'][:40]}"
        assert v["correct"] in v["opties"], f"'correct' staat niet in de opties bij: {v['vraag'][:40]}"
    return data


def vraag_stellen(v, teller, totaal):
    print(f"\n=== Vraag {teller} ({totaal} totaal) ===")
    print(v["vraag"])
    for i, o in enumerate(v["opties"]):
        print(f"  {LETTERS[i]}) {o}")


def lees_antwoord(v):
    while True:
        a = input("\nJouw antwoord (A-D / 1-4, 'q' = stoppen): ").strip().upper()
        if a == "Q":
            return None
        if a in LETTERS[: len(v["opties"])]:
            return v["opties"][LETTERS.index(a)]
        if a.isdigit() and 1 <= int(a) <= len(v["opties"]):
            return v["opties"][int(a) - 1]
        print("Ongeldig antwoord, probeer opnieuw.")


def drill(vragen, rng):
    todo = list(vragen)
    rng.shuffle(todo)
    first_try_goed = 0
    asked = set()
    wrong_queue = []
    teller = 0
    while todo or wrong_queue:
        if wrong_queue:
            v = wrong_queue.pop(0)
        else:
            v = todo.pop(0)
        teller += 1
        id_v = v["vraag"]
        eerste_keer = id_v not in asked
        asked.add(id_v)
        vraag_stellen(v, teller, len(vragen))
        antwoord = lees_antwoord(v)
        if antwoord is None:
            print("\nGestopt.")
            break
        if antwoord == v["correct"]:
            if eerste_keer:
                first_try_goed += 1
            print("✅ Correct!")
        else:
            print(f"❌ Niet goed. Het juiste antwoord was: {v['correct']}")
            wrong_queue.append(v)
        print(f"\nFeedback: {v['feedback']}")
    return first_try_goed, len(asked), teller


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--sync" in sys.argv:
        import subprocess
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "drive_sync.py")], check=False)
    pad = kies_bestand(args[0] if args else None)
    vragen = laad_vragen(pad)
    rng = random.Random()
    print(f"\nBestand: {os.path.basename(pad)} — {len(vragen)} vragen geladen.")
    while True:
        goed, beantwoord, gesteld = drill(vragen, rng)
        if beantwoord == 0:
            break
        pct = round(100 * goed / beantwoord) if beantwoord else 0
        print(f"\n🏁 Eindresultaat: {goed} van {beantwoord} vragen bij de eerste keer goed ({pct}%).")
        again = input("Nog een keer oefenen? (j/n): ").strip().lower()
        if again != "j":
            break


if __name__ == "__main__":
    main()
