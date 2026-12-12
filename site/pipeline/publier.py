"""Lundi, après l'envoi : met en ligne la version web du numéro RÉELLEMENT envoyé par Brevo
(avec les corrections faites dans l'éditeur Brevo) sur /numeros/AAAA-MM-JJ et /numeros/dernier.
Ne fait rien tant que la campagne n'est pas envoyée : l'envoi reste décidé dans Brevo par l'équipe."""
import datetime as dt, json, os, re
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
B, DATA = ROOT / "_brouillon", ROOT / "data"
SITE = "https://uppercut.synervo.fr"


def derniere_campagne_envoyee():
    """Mode abonnement : le HTML est collé à la main dans Brevo, on retrouve la dernière campagne envoyée
    dont le nom commence par « Uppercut », envoyée il y a moins de 3 jours."""
    r = requests.get("https://api.brevo.com/v3/emailCampaigns",
                     headers={"api-key": os.environ["BREVO_API_KEY"], "accept": "application/json"},
                     params={"status": "sent", "limit": 20, "sort": "desc"}, timeout=30)
    r.raise_for_status()
    limite = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=3)
    for c in r.json().get("campaigns", []):
        envoi = c.get("sentDate") or c.get("scheduledAt") or ""
        try:
            quand = dt.datetime.fromisoformat(envoi.replace("Z", "+00:00"))
        except Exception:
            continue
        if c.get("name", "").lower().startswith("uppercut") and quand >= limite:
            return c["id"]
    return None


def main():
    f = B / "rapport.json"
    rapport = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    rapport.setdefault("date", dt.date.today().isoformat())
    rapport.setdefault("numero", "?")
    cid = rapport.get("brevo_campagne") or derniere_campagne_envoyee()
    if not cid:
        print("Aucune campagne Uppercut envoyée trouvée dans Brevo : rien à publier."); return
    cible = ROOT / "numeros" / f"{rapport['date']}.html"
    if cible.exists():
        print(f"Numéro du {rapport['date']} déjà publié."); return
    r = requests.get(f"https://api.brevo.com/v3/emailCampaigns/{cid}",
                     headers={"api-key": os.environ["BREVO_API_KEY"], "accept": "application/json"}, timeout=30)
    r.raise_for_status()
    camp = r.json()
    if camp.get("status") != "sent":
        print(f"Campagne {cid} pas encore envoyée (statut : {camp.get('status')}). Rien à publier.")
        return
    html = camp.get("htmlContent", "")
    # Version web : pas de personnalisation ni de lien de désinscription propre à un abonné
    html = re.sub(r"\{\{\s*unsubscribe\s*\}\}", SITE + "/", html)
    html = re.sub(r"\{\{\s*contact\.[A-Z_]+\s*\}\}", "", html)
    (ROOT / "numeros").mkdir(exist_ok=True)
    for nom in (rapport["date"], "dernier"):
        (ROOT / "numeros" / f"{nom}.html").write_text(html, encoding="utf-8")
    aujourd = dt.date.today().isoformat()
    for nom, cle in (("tutos.json", "valide_par"), ("stats.json", "chiffre")):
        fi = DATA / nom
        items = json.loads(fi.read_text(encoding="utf-8"))
        for it in items:
            if it.get(cle) and not it.get("utilise_le"):
                it["utilise_le"] = aujourd
                break
        fi.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "intro.md").write_text("<!-- Intro du prochain numéro, écrite À LA MAIN (2-3 lignes). -->\n", encoding="utf-8")
    print(f"Numéro {rapport['numero']} publié sur /numeros/{rapport['date']} et /numeros/dernier")


if __name__ == "__main__":
    main()
