"""Calendrier des combats à venir : fusion API MMA + calendrier manuel (data/calendrier.csv),
liens « Ajouter à Google Agenda » et fichier JSON pour la page /calendrier du site."""
import datetime as dt, json, urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
JOURS = ["Lun.", "Mar.", "Mer.", "Jeu.", "Ven.", "Sam.", "Dim."]


def _gcal(titre, debut, details, journee):
    if journee:
        dates = f"{debut:%Y%m%d}/{(debut + dt.timedelta(days=1)):%Y%m%d}"
    else:
        u = debut.astimezone(dt.timezone.utc)
        dates = f"{u:%Y%m%dT%H%M%SZ}/{(u + dt.timedelta(hours=3)):%Y%m%dT%H%M%SZ}"
    q = {"action": "TEMPLATE", "text": titre, "dates": dates, "details": details}
    return "https://calendar.google.com/calendar/render?" + urllib.parse.urlencode(q)


def evenements(cfg, donnees):
    tz = ZoneInfo(cfg["timezone"])
    out = []
    for c in donnees["programme_mma"]:
        if not c.get("principal"):
            continue
        brut = c.get("date") or ""
        try:
            debut = dt.datetime.fromisoformat(brut.replace("Z", "+00:00"))
            debut = debut.astimezone(tz) if debut.tzinfo else debut.replace(tzinfo=tz)
            journee = len(brut) <= 10
        except Exception:
            continue
        out.append({"debut": debut, "journee": journee, "discipline": "MMA", "affiche": f"{c['a']} vs {c['b']}",
                    "evenement": c.get("evenement", ""), "diffuseur": ""})
    for c in donnees["programme_manuel"]:
        d = dt.date.fromisoformat(c["date"])
        h = (c.get("heure") or "").replace("h", ":").strip()
        try:
            hh, mm = (h.split(":") + ["0"])[:2]
            debut, journee = dt.datetime(d.year, d.month, d.day, int(hh), int(mm or 0), tzinfo=tz), False
        except Exception:
            debut, journee = dt.datetime(d.year, d.month, d.day, tzinfo=tz), True
        out.append({"debut": debut, "journee": journee, "discipline": c.get("discipline") or "Autre", "affiche": c["affiche"],
                    "evenement": c.get("evenement", ""), "diffuseur": c.get("diffuseur", "")})
    out.sort(key=lambda e: (e["debut"].date(), e["journee"], e["debut"]))  # le jour même : combats à heure connue d'abord
    for e in out:
        d = e["debut"]
        e["date"] = d.date().isoformat()
        e["jour"] = f"{JOURS[d.weekday()]} {d.day}"
        e["heure"] = "" if e["journee"] else f"{d:%Hh%M}"
        details = " · ".join(x for x in (e["evenement"], e["diffuseur"], "Calendrier Uppercut : " + cfg["site"] + "/calendrier") if x)
        e["agenda"] = _gcal(f"{e['affiche']} ({e['discipline']})", d, details, e["journee"])
        e["iso"] = d.isoformat()
    return out


def ecrire_json(evts):
    """Publie le calendrier pour la page /calendrier (assets/calendrier.json)."""
    f = ROOT / "assets" / "calendrier.json"
    f.parent.mkdir(exist_ok=True)
    champs = ("date", "jour", "heure", "iso", "journee", "discipline", "affiche", "evenement", "diffuseur", "agenda")
    f.write_text(json.dumps({"maj": dt.date.today().isoformat(), "evenements": [{k: e[k] for k in champs} for e in evts]},
                            ensure_ascii=False, indent=1), encoding="utf-8")
