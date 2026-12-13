"""Uppercut — génération hebdomadaire.
Usage :
  python -m pipeline.run                 # collecte + rédaction + contrôle + brouillon Brevo + page web
  python -m pipeline.run --sans-brevo    # tout sauf la création du brouillon (test)
  python -m pipeline.run --demo          # données et rédaction fictives, aucun appel externe (développement)
Le brouillon n'est JAMAIS envoyé aux abonnés automatiquement : Nathan ou Jules relit, écrit l'intro et clique sur Envoyer.
"""
import argparse, datetime as dt, json, os, shutil, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import yaml
from . import calendrier, collecte, controle, rendu

ROOT = Path(__file__).resolve().parent.parent


def numero_suivant():
    f = ROOT / "data" / "numero.txt"
    n = int(f.read_text().strip()) + 1 if f.exists() else 1
    return n, f


def numero_de_la_semaine(date_numero):
    """Mode abonnement : un numéro par date d'envoi, stable si on régénère le même numéro plusieurs fois.
    data/numeros.json garde la correspondance date -> n°. Les dossiers de test ne sont pas comptés."""
    f = ROOT / "data" / "numeros.json"
    table = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if date_numero not in table:
        table[date_numero] = max(table.values(), default=0) + 1
        f.write_text(json.dumps(table, indent=2), encoding="utf-8")
    return table[date_numero]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sans-brevo", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--hors-api", metavar="DOSSIER",
                    help="Mode abonnement : données et rédaction préparées par Claude dans le projet "
                         "(DOSSIER/donnees.json + DOSSIER/redaction.json). Aucun appel à l'API Claude ni à Brevo.")
    args = ap.parse_args()
    cfg = yaml.safe_load((Path(__file__).parent / "config.yaml").read_text(encoding="utf-8"))
    aujourdhui = dt.datetime.now(ZoneInfo(cfg["timezone"])).date()

    if args.hors_api:
        src = Path(args.hors_api)
        donnees = json.loads((src / "donnees.json").read_text(encoding="utf-8"))
        # Fichiers data/ de Nathan prioritaires ; à défaut, ce que Claude a préparé dans donnees.json
        base = collecte.manuels()
        for k, v in (donnees.get("manuels") or {}).items():
            if v and not base.get(k):
                base[k] = v
        donnees["manuels"] = base
        # Calendrier : data/calendrier.csv (4 mois) + combats repérés par Claude, sans doublon
        jour = dt.date.fromisoformat(donnees["date"])
        csv_evts = collecte.calendrier_manuel(cfg, jour - dt.timedelta(days=2), jours=120)
        vus = {(e["date"], e["affiche"].lower()) for e in donnees.get("programme_manuel", [])}
        donnees["programme_manuel"] = donnees.get("programme_manuel", []) + [e for e in csv_evts if (e["date"], e["affiche"].lower()) not in vus]
        donnees.setdefault("alertes", [])
        redac = json.loads((src / "redaction.json").read_text(encoding="utf-8"))
        evts = calendrier.evenements(cfg, donnees)
        calendrier.ecrire_json(evts)
        pbs = controle.controler(redac, donnees, verifier_liens=False)
        args.sans_brevo = True
    elif args.demo:
        fx = Path(__file__).parent / "fixtures"
        donnees = json.loads((fx / "donnees_demo.json").read_text(encoding="utf-8"))
        redac = json.loads((fx / "redaction_demo.json").read_text(encoding="utf-8"))
        evts = calendrier.evenements(cfg, donnees)
        pbs = controle.controler(redac, donnees, verifier_liens=False)
    else:
        # Vérifie les secrets avant de commencer, avec un message clair
        requis = ["ANTHROPIC_API_KEY"] + ([] if args.sans_brevo else ["BREVO_API_KEY"])
        manquants = [k for k in requis if not os.environ.get(k, "").strip()]
        if manquants:
            sys.exit("Secret(s) GitHub manquant(s) ou vide(s) : " + ", ".join(manquants)
                     + ". À créer dans Settings > Secrets and variables > Actions > onglet Secrets > New repository secret.")
        if not os.environ.get("APISPORTS_KEY", "").strip():
            print("Attention : APISPORTS_KEY absent, pas de résultats ni de calendrier MMA.")
        donnees = collecte.tout(cfg, aujourdhui)
        if not donnees["actus"]:
            sys.exit("Aucune actu collectée : arrêt (vérifier les flux RSS).")
        from . import redaction
        evts = calendrier.evenements(cfg, donnees)
        calendrier.ecrire_json(evts)          # page /calendrier du site
        redac = redaction.rediger(cfg, donnees, evts)
        pbs = controle.controler(redac, donnees)

    n, fnum = numero_suivant()
    if args.hors_api and not str(args.hors_api).rstrip("/").endswith("-test"):
        n = numero_de_la_semaine(donnees["date"])
    email = rendu.assembler(cfg, donnees, redac, n, evts, "email", rendu.liens_sondage(donnees["manuels"], "email", cfg["site"], donnees["date"]))
    web = rendu.assembler(cfg, donnees, redac, n, evts, "web", rendu.liens_sondage(donnees["manuels"], "web", cfg["site"], donnees["date"]))
    pbs += controle.controler_email(email)

    # Brouillons dans _brouillon/ : les dossiers commençant par « _ » ne sont pas publiés par GitHub Pages.
    # La version web est mise en ligne après l'envoi par Brevo (workflow « Publier », lundi), à partir du mail réellement envoyé.
    B = ROOT / "_brouillon"
    B.mkdir(exist_ok=True)
    (B / "email.html").write_text(email, encoding="utf-8")
    (B / "web.html").write_text(web, encoding="utf-8")
    rapport = {"numero": n, "date": donnees["date"], "objet": redac["objet"], "alertes_collecte": donnees["alertes"],
               "a_verifier": pbs, "intro_manquante": not donnees["manuels"]["intro"], "posts_reseaux": redac.get("posts_reseaux", [])}
    (B / "rapport.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")

    if not args.demo and not args.sans_brevo:
        from . import brevo
        cid = brevo.creer_brouillon(cfg, redac["objet"], redac["preheader"], email, f"Uppercut n°{n} — {donnees['date']}")
        rapport["brevo_campagne"] = cid
        fnum.write_text(str(n))
    print(json.dumps(rapport, ensure_ascii=False, indent=2))
    # Résumé lisible dans l'onglet Actions de GitHub
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write(f"## Uppercut n°{n} — {redac['objet']}\n\n")
            if rapport.get("brevo_campagne"):
                s.write(f"✅ Brouillon créé dans Brevo (Campagnes > Brouillons, campagne n°{rapport['brevo_campagne']}). Relis-le, corrige, puis **Programmer → lundi 7h00**.\n\n")
            else:
                s.write("ℹ️ Test sans Brevo : aperçu dans `_brouillon/web.html`.\n\n")
            s.write("**À vérifier avant envoi :**\n" + ("\n".join(f"- {p}" for p in pbs) or "- rien de signalé") + "\n\n")
            if rapport["intro_manquante"]:
                s.write("⚠️ **Intro à écrire** dans le brouillon Brevo.\n\n")
            if donnees["alertes"]:
                s.write("**Alertes de collecte :**\n" + "\n".join(f"- {a}" for a in donnees["alertes"]) + "\n")


if __name__ == "__main__":
    main()
