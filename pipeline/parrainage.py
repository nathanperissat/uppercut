"""Parrainage Uppercut, sans API : on travaille sur l'export CSV des contacts Brevo.

  python -m pipeline.parrainage codes  export.csv   # donne un CODE aux abonnés qui n'en ont pas -> codes_a_importer.csv
  python -m pipeline.parrainage compter export.csv  # compte les filleuls de chaque parrain -> filleuls.csv + paliers atteints

Export Brevo : Contacts > liste Uppercut > Exporter, avec les colonnes EMAIL, CODE et PARRAIN.
Import Brevo : Contacts > Importer > fichier CSV, « mettre à jour les contacts existants » coché.
Les fichiers produits contiennent des e-mails : ne pas les déposer sur GitHub (le dépôt est public).
"""
import csv, secrets, sys
from collections import Counter
from pathlib import Path

ABC = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # même alphabet que la landing (pas de 0/O ni 1/I/L)
PALIERS = [(10, "20 % + bêta-test prioritaire"), (3, "accès prioritaire + 10 %")]


def lire(chemin):
    texte = Path(chemin).read_text(encoding="utf-8-sig")
    sep = ";" if texte.split("\n", 1)[0].count(";") > texte.split("\n", 1)[0].count(",") else ","
    lignes = list(csv.DictReader(texte.splitlines(), delimiter=sep))
    norm = lambda d: {k.strip().upper(): (v or "").strip() for k, v in d.items() if k}
    return [norm(l) for l in lignes]


def ecrire(chemin, entetes, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(entetes)
        w.writerows(lignes)


def codes(chemin):
    contacts = lire(chemin)
    pris = {c.get("CODE", "").upper() for c in contacts if c.get("CODE")}
    nouveaux = []
    for c in contacts:
        if c.get("EMAIL") and not c.get("CODE"):
            code = "".join(secrets.choice(ABC) for _ in range(6))
            while code in pris:
                code = "".join(secrets.choice(ABC) for _ in range(6))
            pris.add(code)
            nouveaux.append((c["EMAIL"], code))
    ecrire("codes_a_importer.csv", ["EMAIL", "CODE"], nouveaux)
    print(f"{len(nouveaux)} code(s) créé(s) sur {len(contacts)} contacts -> codes_a_importer.csv")


def compter(chemin):
    contacts = lire(chemin)
    par_code = {c["CODE"].upper(): c["EMAIL"] for c in contacts if c.get("CODE") and c.get("EMAIL")}
    mails = {c["EMAIL"].lower() for c in contacts if c.get("EMAIL")}
    n = Counter()
    for c in contacts:
        p = c.get("PARRAIN", "").upper()
        # un filleul ne compte que si le parrain existe et n'est pas lui-même
        if p and p in par_code and par_code[p].lower() != c.get("EMAIL", "").lower():
            n[p] += 1
    ecrire("filleuls.csv", ["EMAIL", "NB_FILLEULS"], [(par_code[k], v) for k, v in n.most_common()])
    print(f"{sum(n.values())} filleul(s) pour {len(n)} parrain(s) -> filleuls.csv (importable dans Brevo)")
    for k, v in n.most_common():
        palier = next((txt for seuil, txt in PALIERS if v >= seuil), "")
        if palier:
            print(f"  PALIER  {par_code[k]} : {v} filleuls -> {palier}")
    print(f"({len(mails)} contacts dans l'export. Vérifier à la main les filleuls des parrains qui atteignent un palier.)")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("codes", "compter"):
        sys.exit(__doc__)
    {"codes": codes, "compter": compter}[sys.argv[1]](sys.argv[2])
