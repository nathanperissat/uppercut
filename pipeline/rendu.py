"""Assemblage du numéro : template e-mail + version web."""
import datetime as dt, html
from pathlib import Path
import chevron

TPL = (Path(__file__).parent / "templates" / "email.html").read_text(encoding="utf-8")
JOURS = ["Lun.", "Mar.", "Mer.", "Jeu.", "Ven.", "Sam.", "Dim."]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def _programme(donnees):
    lignes = []
    for c in donnees["programme_mma"]:
        if not c.get("principal"):
            continue
        d = dt.date.fromisoformat((c.get("date") or "")[:10])
        lignes.append({"tri": d.isoformat(), "jour": f"{JOURS[d.weekday()]} {d.day}", "heure": "", "affiche": f"{c['a']} vs {c['b']}",
                       "evenement": c["evenement"], "diffuseur": ""})
    for c in donnees["programme_manuel"]:
        d = dt.date.fromisoformat(c["date"])
        lignes.append({"tri": d.isoformat(), "jour": f"{JOURS[d.weekday()]} {d.day}", "heure": c.get("heure", ""),
                       "affiche": c["affiche"], "evenement": c["evenement"], "diffuseur": c.get("diffuseur", "")})
    return sorted(lignes, key=lambda x: x["tri"])[:8]


def sourcer(donnees, item):
    """Complète une actu rédigée avec le nom du média et le titre exact de l'article, d'après son lien."""
    a = next((x for x in donnees["actus"] if x["lien"] == item.get("lien")), None)
    return item | {"source": a["source"] if a else "[SOURCE À VÉRIFIER]", "source_titre": a["titre"] if a else "[TITRE À VÉRIFIER]"}


def assembler(cfg, donnees, redac, numero, version="email", sondage_liens=None):
    m, une = donnees["manuels"], sourcer(donnees, redac["une"])
    breves = [sourcer(donnees, b) for b in redac["breves"]]
    d = dt.date.fromisoformat(donnees["date"])
    intro = m["intro"] or "<strong style='color:#ff6b6b'>[INTRO À ÉCRIRE PAR NATHAN OU JULES]</strong>"
    resultats = [{"vainqueur": r["vainqueur"], "perdant": r["perdant"], "methode": r["methode"], "evenement": r["evenement"]}
                 for r in donnees["resultats"]]
    prog = _programme(donnees)
    ctx = {
        "objet": redac["objet"], "preheader": redac["preheader"], "numero": numero, "date": f"{d.day} {MOIS[d.month-1]} {d.year}",
        "intro": html.escape(intro) if m["intro"] else intro, "signature": cfg["signature_par_defaut"],
        "une_tag": une["tag"], "une_titre": une["titre"], "une_contexte": une["contexte"], "une_faits": une["faits"],
        "une_enjeu": une["enjeu"], "une_sac": une["sac"], "une_source": une["source"], "une_source_titre": une["source_titre"], "une_source_lien": une["lien"],
        "has_resultats": bool(resultats), "resultats": resultats,
        "breves": breves, "has_programme": bool(prog), "programme": prog,
        "tuto": m["tuto"], "stat": m["stat"], "labo": m["labo"], "lien_beta": None,
        "sondage": ({"question": m["sondage"]["question"], "choix": sondage_liens} if m["sondage"] and sondage_liens else None),
        "site": cfg["site"],
        # Brevo remplace {{ unsubscribe }} à l'envoi ; sur le web, lien vers la page d'accueil
        "unsubscribe": "{{ unsubscribe }}" if version == "email" else cfg["site"] + "/",
    }
    return chevron.render(TPL, ctx)


def liens_sondage(m, version="email"):
    """Un lien par choix vers Tally ; l'e-mail du lecteur est passé en champ caché (personnalisation Brevo)."""
    s = m.get("sondage")
    if not s:
        return None
    email = "{{ contact.EMAIL }}" if version == "email" else ""
    return [{"label": c, "lien": f"{s['tally_url']}?choix={c.replace(' ', '+')}&email={email}"} for c in s["choix"]]
