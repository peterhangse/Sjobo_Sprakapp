"""Räknar ihop datafilerna till data/oversikt.json, så att appen hämtar en liten fil i stället för alla.

Kör från repo-roten efter varje ändring i data/:

    python3 scripts/oversikt.py              # skriver filen
    python3 scripts/oversikt.py --kontroll   # skriver inget, slutar med fel om filen är inaktuell

Sidorna "Välj kommun" och "Sämst i klassen" läser bara den här filen. Driftsättningen kör
skriptet före varje publicering, så siffrorna på webben följer alltid datafilerna.
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MAL = os.path.join(ROOT, "data", "oversikt.json")


def kommun_id():
    with open(os.path.join(ROOT, "src", "kommuner.js"), encoding="utf-8") as fh:
        return re.findall(r'\{ id: "([a-z]+)"', fh.read())


def rakna():
    """Samma räkning som appen gjorde förut: fel, akuta fel och antal sidor per kommun med datafil."""
    kommuner = {}
    for kid in kommun_id():
        fil = os.path.join(ROOT, "data", kid + ".json")
        if not os.path.exists(fil):
            continue
        with open(fil, encoding="utf-8") as fh:
            items = json.load(fh).get("items")
        if isinstance(items, list):
            kommuner[kid] = {"fel": len(items), "akuta": sum(1 for i in items if i.get("a")),
                             "sidor": len({i.get("u") for i in items})}
    return json.dumps({"kommuner": kommuner}, ensure_ascii=False, indent=1) + "\n"


def main():
    ny = rakna()
    if "--kontroll" in sys.argv[1:]:
        with open(MAL, encoding="utf-8") as fh:
            if fh.read() != ny:
                sys.exit("data/oversikt.json är inaktuell. Kör: python3 scripts/oversikt.py")
        print("data/oversikt.json stämmer med datafilerna.")
        return
    with open(MAL, "w", encoding="utf-8") as fh:
        fh.write(ny)
    print(f"Skrev data/oversikt.json: {len(json.loads(ny)['kommuner'])} kommuner.")


if __name__ == "__main__":
    main()
