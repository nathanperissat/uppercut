"""Création du brouillon de campagne dans Brevo (jamais d'envoi automatique aux abonnés)."""
import os, requests

API = "https://api.brevo.com/v3"


def _h():
    return {"api-key": os.environ["BREVO_API_KEY"], "accept": "application/json", "content-type": "application/json"}


def creer_brouillon(cfg, objet, preheader, html, nom):
    b = cfg["brevo"]
    if not b["list_id"]:
        raise RuntimeError("brevo.list_id n'est pas renseigné dans pipeline/config.yaml")
    corps = {"name": nom, "subject": objet, "previewText": preheader, "htmlContent": html,
             "sender": {"name": b["sender_name"], "email": b["sender_email"]}, "replyTo": b["reply_to"],
             "recipients": {"listIds": [int(b["list_id"])]}}
    r = requests.post(f"{API}/emailCampaigns", headers=_h(), json=corps, timeout=30)
    if r.status_code >= 300:
        raise RuntimeError(f"Brevo {r.status_code} : {r.text}")
    cid = r.json()["id"]
    if b.get("test_list_id"):
        # Envoi du brouillon à la liste de test (Nathan, Jules) pour relecture sur téléphone
        requests.post(f"{API}/emailCampaigns/{cid}/sendTest", headers=_h(), json={}, timeout=30)
    return cid
