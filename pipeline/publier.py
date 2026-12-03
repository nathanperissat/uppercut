"""Après l'envoi dans Brevo : met en ligne la version web du numéro (/numeros/AAAA-MM-JJ et /numeros/dernier)
et marque la fiche tuto et la stat comme utilisées. Lancé à la main (workflow « Publier »)."""
import datetime as dt, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B, DATA = ROOT / "_brouillon", ROOT / "data"


def main():
    rapport = json.loads((B / "rapport.json").read_text(encoding="utf-8"))
    # numeros/AAAA-MM-JJ.html et numeros/dernier.html (servis à /numeros/AAAA-MM-JJ et /numeros/dernier)
    (ROOT / "numeros").mkdir(exist_ok=True)
    for nom in (rapport["date"], "dernier"):
        shutil.copy(B / "web.html", ROOT / "numeros" / f"{nom}.html")
    aujourd = dt.date.today().isoformat()
    for nom, cle in (("tutos.json", "valide_par"), ("stats.json", "chiffre")):
        f = DATA / nom
        items = json.loads(f.read_text(encoding="utf-8"))
        for it in items:
            if it.get(cle) and not it.get("utilise_le"):
                it["utilise_le"] = aujourd
                break
        f.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "intro.md").write_text("<!-- Intro du prochain numéro, écrite À LA MAIN (2-3 lignes). -->\n", encoding="utf-8")
    print(f"Numéro {rapport['numero']} publié sur /numeros/{rapport['date']} et /numeros/dernier")


if __name__ == "__main__":
    main()
