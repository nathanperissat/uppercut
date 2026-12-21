"""Assemblage du numéro : template e-mail + version web.
Structure : intro · LE RÉCAP (Une, résultats, brèves) · À VENIR (calendrier, avant les combats, côté matos) · rubriques."""
import datetime as dt, html
from urllib.parse import quote
from pathlib import Path
import chevron

TPL = (Path(__file__).parent / "templates" / "email.html").read_text(encoding="utf-8")
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def sourcer(donnees, item):
    """Complète une actu rédigée avec le nom du média et le titre exact de l'article, d'après son lien (règle n°1)."""
    a = next((x for x in donnees["actus"] if x["lien"] == item.get("lien")), None)
    return item | {"source": a["source"] if a else "[SOURCE À VÉRIFIER]", "source_titre": a["titre"] if a else "[TITRE À VÉRIFIER]"}


def assembler(cfg, donnees, redac, numero, evts, version="email", sondage_liens=None):
    m, rub = donnees["manuels"], cfg.get("rubriques", {})
    une = sourcer(donnees, redac["une"])
    breves = [sourcer(donnees, b) for b in redac.get("breves", [])]
    a_venir = [sourcer(donnees, b) for b in redac.get("a_venir", [])]
    matos = [sourcer(donnees, b) for b in redac.get("matos", [])]
    d = dt.date.fromisoformat(donnees["date"])
    intro = m["intro"] or "<strong style='color:#ff6b6b'>[INTRO À ÉCRIRE PAR NATHAN OU JULES]</strong>"
    resultats = [{"vainqueur": r["vainqueur"], "perdant": r["perdant"], "methode": r["methode"], "evenement": r["evenement"]}
                 for r in donnees["resultats"]]
    # Email : les combats des 14 prochains jours (8 max). La page /calendrier, elle, reçoit tout.
    fin = (d + dt.timedelta(days=13)).isoformat()
    prog = [e for e in evts if d.isoformat() <= e["date"] <= fin][:8]
    ref = "{{ contact.CODE }}" if version == "email" else ""
    msg = ("Je lis Uppercut, la newsletter sports de combat du lundi matin (5 min, gratuite). "
           "Le numéro de la semaine et l'inscription ici : ")
    ctx = {
        "objet": redac["objet"], "preheader": redac["preheader"], "numero": numero, "date": f"{d.day} {MOIS[d.month-1]} {d.year}",
        "intro": html.escape(intro) if m["intro"] else intro, "signature": cfg["signature_par_defaut"],
        "une_tag": une["tag"], "une_titre": une["titre"], "une_contexte": une["contexte"], "une_faits": une["faits"],
        "une_enjeu": une["enjeu"], "une_sac": une["sac"], "une_source": une["source"], "une_source_titre": une["source_titre"], "une_source_lien": une["lien"],
        "has_resultats": bool(resultats), "resultats": resultats,
        "resultats_sources": ", ".join(dict.fromkeys(r["source"] for r in donnees["resultats"] if r.get("source"))), "breves": breves,
        "has_programme": bool(prog), "programme": prog, "a_venir": a_venir, "has_a_venir": bool(a_venir),
        "matos": matos, "has_matos": bool(matos),
        "tuto": m["tuto"] if rub.get("tuto") else None,
        "stat": m["stat"] if rub.get("stat", True) else None,
        "labo": m["labo"] if rub.get("labo", True) else None, "lien_beta": None,
        "sondage": ({"question": m["sondage"]["question"], "choix": sondage_liens,
                     "resultat_precedent": m["sondage"].get("resultat_precedent", "")}
                    if rub.get("sondage", True) and m["sondage"] and sondage_liens else None),
        # Parrainage : dans l'e-mail, Brevo remplace {{ contact.CODE }} par le code de l'abonné (placé en fin d'URL,
        # hors de quote(), sinon les accolades seraient encodées et Brevo ne le remplacerait pas). Sur le web : pas de code.
        "partage_whatsapp": "https://wa.me/?text=" + quote(msg + cfg["site"] + "/?source=partage-whatsapp&ref=") + ref,
        "partage_mail": "mailto:?subject=" + quote("Je te conseille Uppercut 🥊") + "&body="
                        + quote("Salut,\n\n" + msg + cfg["site"] + "/?source=partage-mail&ref=") + ref,
        "lien_perso": (cfg["site"] + "/?ref=" + ref) if version == "email" else None,
        "site": cfg["site"],
        # Brevo remplace {{ unsubscribe }} à l'envoi ; sur le web, lien vers la page d'accueil
        "unsubscribe": "{{ unsubscribe }}" if version == "email" else cfg["site"] + "/",
    }
    return chevron.render(TPL, ctx)


def liens_sondage(m, version="email", site="", semaine=""):
    """Sondage Tally : un lien par choix. Le paramètre ?choix= présélectionne la réponse dans le formulaire
    (bloc à choix multiple avec « Default answer » = champ caché « choix »). Le lecteur n'a plus qu'à valider.
    Aucune donnée personnelle n'est transmise à Tally."""
    s = m.get("sondage")
    if not s or not s.get("tally_url"):
        return None
    base = s["tally_url"].rstrip("/")
    return [{"label": c, "lien": f"{base}?choix={quote(c)}"} for c in s["choix"]]
