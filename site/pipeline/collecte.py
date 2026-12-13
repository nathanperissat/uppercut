"""Collecte des données de la semaine : résultats et programme MMA (API-Sports), calendrier manuel,
actus RSS, contenus manuels (intro, labo, tuto, stat, sondage)."""
import csv, html, json, os, re, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo
import requests, feedparser

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MMA_API = "https://v1.mma.api-sports.io"


def _lire_md(nom):
    t = (DATA / nom).read_text(encoding="utf-8") if (DATA / nom).exists() else ""
    return re.sub(r"<!--.*?-->", "", t, flags=re.S).strip()


def mma(cfg, aujourdhui):
    """Résultats des N derniers jours et programme des N prochains jours.
    Format API-Sports MMA v1 (champs lus de façon défensive : à valider au premier appel réel)."""
    cle = os.environ.get("APISPORTS_KEY")
    if not cfg["mma"]["enabled"] or not cle:
        return [], [], ["MMA : API désactivée ou clé APISPORTS_KEY absente"]
    tz, alertes, resultats, programme = ZoneInfo(cfg["timezone"]), [], [], []
    h = {"x-apisports-key": cle}
    jours = range(-cfg["mma"]["jours_resultats"], cfg["mma"]["jours_programme"] + 1)
    for d in jours:  # 1 requête par jour : ~22 requêtes, sous le quota gratuit de 100/jour
        date = (aujourdhui + dt.timedelta(days=d)).isoformat()
        try:
            r = requests.get(f"{MMA_API}/fights", headers=h, params={"date": date}, timeout=20)
            r.raise_for_status()
            combats = r.json().get("response", [])
        except Exception as e:
            alertes.append(f"MMA {date} : {e}")
            continue
        for c in combats:
            f = c.get("fighters", {})
            a, b = f.get("first", {}) or {}, f.get("second", {}) or {}
            statut = (c.get("status") or {}).get("short", "")
            base = {"id": c.get("id"), "date": c.get("date"), "evenement": c.get("slug") or "",
                    "categorie": c.get("category") or "", "principal": bool(c.get("is_main")),
                    "a": a.get("name", ""), "b": b.get("name", "")}
            if d < 0 and statut in ("FT", "Finished") and (a.get("winner") or b.get("winner")):
                v, p = (a, b) if a.get("winner") else (b, a)
                base.update(vainqueur=v.get("name", ""), perdant=p.get("name", ""), methode=_methode(c, h, alertes))
                resultats.append(base)
            elif d >= 0 and statut in ("NS", "Not Started", ""):
                programme.append(base)
    # priorité aux combats principaux (main event)
    resultats.sort(key=lambda x: (not x["principal"], x["date"] or ""))
    return resultats[: cfg["mma"]["max_resultats"]], programme, alertes


def _methode(c, h, alertes):
    try:
        r = requests.get(f"{MMA_API}/fights/results", headers=h, params={"id": c.get("id")}, timeout=20)
        res = (r.json().get("response") or [{}])[0]
        won, rnd = res.get("won_type") or "", res.get("round")
        return f"{won} R{rnd}".strip() if won else "décision"
    except Exception as e:
        alertes.append(f"MMA méthode {c.get('id')} : {e}")
        return ""


def calendrier_manuel(cfg, aujourdhui, jours=14):
    """Boxe, muay thaï, K1, galas FR : data/calendrier.csv rempli à la main (10 min/semaine)."""
    out, fin = [], aujourdhui + dt.timedelta(days=jours)
    with open(DATA / "calendrier.csv", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            try:
                d = dt.date.fromisoformat(ligne["date"].strip())
            except Exception:
                continue
            if aujourdhui <= d <= fin:
                out.append(ligne | {"date": d.isoformat()})
    return out


def actus(cfg, aujourdhui):
    alertes, items = [], []
    limite = aujourdhui - dt.timedelta(days=cfg["rss_max_age_jours"])
    for src in cfg["rss"]:
        try:
            r = requests.get(src["url"], timeout=20, headers={"User-Agent": "UppercutBot/1.0 (+https://uppercut.synervo.fr)"})
            flux = feedparser.parse(r.content)
        except Exception as e:
            alertes.append(f"RSS {src['nom']} : {e}")
            continue
        for e in flux.entries:
            t = e.get("published_parsed") or e.get("updated_parsed")
            if t and dt.date(*t[:3]) < limite:
                continue
            resume = html.unescape(html.unescape(re.sub(r"<[^>]+>", "", e.get("summary", ""))))[:400]
            items.append({"source": src["nom"], "titre": html.unescape(html.unescape(e.get("title", ""))).strip(), "resume": resume.strip(),
                          "lien": e.get("link", ""), "date": dt.date(*t[:3]).isoformat() if t else ""})
    items.sort(key=lambda x: x["date"], reverse=True)
    return items[: cfg["rss_max_items"]], alertes


def manuels():
    tutos = [t for t in json.loads((DATA / "tutos.json").read_text(encoding="utf-8")) if t.get("valide_par") and not t.get("utilise_le")]
    stats = [s for s in json.loads((DATA / "stats.json").read_text(encoding="utf-8")) if s.get("chiffre") and s.get("source") and not s.get("utilise_le")]
    sondage = json.loads((DATA / "sondage.json").read_text(encoding="utf-8"))
    return {"intro": _lire_md("intro.md"), "labo": _lire_md("labo.md"),
            "tuto": tutos[0] if tutos else None, "stat": stats[0] if stats else None,
            "sondage": sondage if sondage.get("question") and len(sondage.get("choix") or []) >= 2 and sondage.get("tally_url") else None}


def tout(cfg, aujourdhui):
    res, prog, a1 = mma(cfg, aujourdhui)
    news, a2 = actus(cfg, aujourdhui)
    return {"date": aujourdhui.isoformat(), "resultats": res, "programme_mma": prog,
            "programme_manuel": calendrier_manuel(cfg, aujourdhui), "actus": news,
            "manuels": manuels(), "alertes": a1 + a2}
