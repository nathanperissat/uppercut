"""Contrôles automatiques avant brouillon. Chaque problème est listé dans le rapport envoyé à l'équipe :
le brouillon est quand même créé, c'est la relecture humaine qui tranche."""
import re
import requests


def controler(redac, donnees, verifier_liens=True):
    pb = []
    liens_ok = {a["lien"] for a in donnees["actus"]}
    sources = " ".join(f"{a['titre']} {a['resume']}" for a in donnees["actus"]).lower()
    une = redac.get("une", {})
    if len(redac.get("objet", "")) > 60:
        pb.append(f"Objet trop long ({len(redac['objet'])} caractères)")
    if une.get("lien") not in liens_ok:
        pb.append("La Une renvoie vers un lien absent des actus collectées")
    for i, b in enumerate(redac.get("breves", []), 1):
        if b.get("lien") not in liens_ok:
            pb.append(f"Brève {i} : lien absent des actus collectées")
        if b.get("texte", "").count(".") > 3:
            pb.append(f"Brève {i} : plus de 2 phrases ?")
    # Noms propres de la Une absents des sources = risque d'invention
    texte_une = " ".join(str(v) for k, v in une.items() if k not in ("lien", "source", "tag"))
    for nom in set(re.findall(r"\b[A-ZÉÈ][a-zéèëïç]+(?:[- ][A-ZÉÈ][a-zéèëïç]+)+\b", texte_une)):
        if nom.lower() not in sources:
            pb.append(f"Une : « {nom} » n'apparaît dans aucune source, à vérifier")
    total = " ".join([texte_une] + [b.get("texte", "") for b in redac.get("breves", [])])
    if "[À COMPLÉTER]" in total:
        pb.append("Des passages [À COMPLÉTER] restent à remplir")
    if len(texte_une.split()) > 280:
        pb.append(f"Une trop longue ({len(texte_une.split())} mots, cible 200)")
    if verifier_liens:
        for l in {une.get("lien")} | {b.get("lien") for b in redac.get("breves", [])}:
            try:
                if l and requests.head(l, timeout=10, allow_redirects=True).status_code >= 400:
                    pb.append(f"Lien en erreur : {l}")
            except Exception:
                pb.append(f"Lien injoignable : {l}")
    return pb
