"""Contrôles automatiques avant brouillon, alignés sur la charte éditoriale (CHARTE_EDITORIALE.md).
Chaque problème est listé dans le rapport : le brouillon est quand même créé, la relecture humaine tranche."""
import re
import requests

# Mots qui signalent un sujet sensible (accusation, justice, dopage…) : relecture attentive obligatoire.
SENSIBLES = r"accus|dopage|dopé|positif à|plainte|condamn|arrêt[ée]|garde à vue|enquête|tribunal|procès|violence|agress|tricher|triche|truqu|scandale|mensonge|menti"


def _mots(t):
    return re.findall(r"[a-zàâäéèêëïîôöùûüç0-9']+", t.lower())


def _copie(texte, sources, n=8):
    """Renvoie un passage de n mots consécutifs identique à une source (signe de copie), sinon None."""
    m = _mots(texte)
    s = " " + " ".join(_mots(sources)) + " "
    for i in range(len(m) - n + 1):
        bout = " ".join(m[i:i + n])
        if f" {bout} " in s:
            return bout
    return None


def controler(redac, donnees, verifier_liens=True):
    pb = []
    media = {a["lien"]: a["source"] for a in donnees["actus"]}
    textes_sources = " ".join(f"{a['titre']} {a['resume']}" for a in donnees["actus"])
    une = redac.get("une", {})
    breves = redac.get("breves", [])
    autres = [(f"À venir {i}", b) for i, b in enumerate(redac.get("a_venir", []), 1)] + [(f"Matos {i}", b) for i, b in enumerate(redac.get("matos", []), 1)]
    toutes = [(f"Brève {i}", b) for i, b in enumerate(breves, 1)] + autres

    # Règle 1 — source citée : chaque actu doit venir d'un article collecté (média + titre + lien affichés)
    if une.get("lien") not in media:
        pb.append("[Source] La Une renvoie vers un lien absent des articles collectés")
    for nom, b in toutes:
        if b.get("lien") not in media:
            pb.append(f"[Source] {nom} : lien absent des articles collectés")

    # Règle 2 — nos propres mots : pas de passage recopié
    blocs = {"Une": " ".join(str(une.get(k, "")) for k in ("titre", "contexte", "faits", "enjeu", "sac"))}
    blocs.update({nom: f"{b.get('titre', '')} {b.get('texte', '')}" for nom, b in toutes})
    titres = {nom: b.get("titre", "") for nom, b in toutes}  # le titre-chute ne compte pas dans les 2 phrases
    for nom, texte in blocs.items():
        bout = _copie(texte, textes_sources)
        if bout:
            pb.append(f"[Reformulation] {nom} reprend mot pour mot : « {bout} »")
        corps = texte[len(titres.get(nom, "")):] if nom in titres else texte
        if nom != "Une" and len(re.findall(r"[.!?](\s|$)", corps)) > 2:
            pb.append(f"[Longueur] {nom} : plus de 2 phrases ?")

    # Règle 4 — prudence : sujets sensibles et noms propres non sourcés
    for nom, texte in blocs.items():
        mots = sorted(set(m.group(0) for m in re.finditer(SENSIBLES, texte.lower())))
        if mots:
            pb.append(f"[Prudence] {nom} aborde un sujet sensible ({', '.join(mots)}) : vérifier le conditionnel et l'attribution à la source")
    for nom_propre in set(re.findall(r"\b[A-ZÉÈ][a-zéèëïç]+(?:[- ][A-ZÉÈ][a-zéèëïç]+)+\b", blocs["Une"])):
        if nom_propre.lower() not in textes_sources.lower():
            pb.append(f"[Prudence] Une : « {nom_propre} » n'apparaît dans aucune source")

    # Règle 6 — 2 articles maximum par média
    compte = {}
    tous_liens = [une.get("lien")] + [b.get("lien") for _, b in toutes]
    for l in set(x for x in tous_liens if tous_liens.count(x) > 1):
        pb.append(f"[Doublon] Le même article est utilisé deux fois : {l}")
    for l in tous_liens:
        if l in media:
            compte[media[l]] = compte.get(media[l], 0) + 1
    for m, n in compte.items():
        if n > 2:
            pb.append(f"[Diversité] {n} articles de {m} (2 maximum)")

    # Divers
    if len(redac.get("objet", "")) > 60:
        pb.append(f"[Objet] trop long ({len(redac['objet'])} caractères)")
    tout = " ".join(blocs.values())
    if "[À COMPLÉTER]" in tout:
        pb.append("[À compléter] des passages restent à remplir")
    if len(blocs["Une"].split()) > 280:
        pb.append(f"[Longueur] Une trop longue ({len(blocs['Une'].split())} mots, cible 200)")
    if verifier_liens:
        for l in set(tous_liens):
            try:
                if l and requests.head(l, timeout=10, allow_redirects=True).status_code >= 400:
                    pb.append(f"[Lien] en erreur : {l}")
            except Exception:
                pb.append(f"[Lien] injoignable : {l}")
    return pb


def controler_email(html):
    """Règle 5 — RGPD / prospection : désinscription, identification de l'éditeur, absence d'images de médias."""
    pb = []
    if "{{ unsubscribe }}" not in html:
        pb.append("[RGPD] Lien de désinscription absent")
    if "édité par" not in html:
        pb.append("[RGPD] Identification de l'éditeur absente du pied de page")
    for src in re.findall(r'<img[^>]+src="([^"]+)"', html):
        if "synervo.fr" not in src:
            pb.append(f"[Images] Image externe interdite : {src}")
    return pb
