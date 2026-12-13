"""Lundi, après l'envoi : met en ligne la version web du numéro RÉELLEMENT envoyé par Brevo
(avec les corrections faites dans l'éditeur Brevo) sur /numeros/AAAA-MM-JJ et /numeros/dernier.
Ne fait rien tant que la campagne n'est pas envoyée : l'envoi reste décidé dans Brevo par l'équipe."""
import datetime as dt, json, os, re
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
B, DATA = ROOT / "_brouillon", ROOT / "data"
SITE = "https://uppercut.synervo.fr"


def brevo_get(url, **params):
    """Appel à l'API Brevo avec un message d'erreur lisible dans l'onglet Actions."""
    cle = os.environ.get("BREVO_API_KEY", "").strip()
    if not cle:
        raise SystemExit("Secret BREVO_API_KEY absent ou vide : Settings > Secrets and variables > Actions.")
    r = requests.get(url, headers={"api-key": cle, "accept": "application/json"}, params=params or None, timeout=30)
    if r.status_code == 401:
        raise SystemExit("Brevo refuse la clé (401) : " + r.text[:300]
                         + "\n- « unrecognised IP address » : Brevo > Paramètres > Sécurité > IP autorisées > désactiver le blocage pour les clés API."
                         + "\n- « Key not found » : la clé est fausse, ou c'est une clé SMTP au lieu d'une clé API v3.")
    r.raise_for_status()
    return r.json()


def derniere_campagne_envoyee():
    """Mode abonnement : le HTML est collé à la main dans Brevo, on retrouve la dernière campagne envoyée
    dont le nom commence par « Uppercut », envoyée il y a moins de 3 jours."""
    data = brevo_get("https://api.brevo.com/v3/emailCampaigns", status="sent", limit=20, sort="desc")
    limite = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=3)
    for c in data.get("campaigns", []):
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
    camp = brevo_get(f"https://api.brevo.com/v3/emailCampaigns/{cid}")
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
