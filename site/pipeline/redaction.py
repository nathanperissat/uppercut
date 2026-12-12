"""Rédaction par Claude : Une, brèves, objet, posts réseaux. Les résultats et le programme ne passent PAS par l'IA."""
import json, os, re
from pathlib import Path

PROMPT = (Path(__file__).parent / "prompts" / "style_uppercut.md").read_text(encoding="utf-8")


def medias_en_trop(redac, donnees):
    media = {a["lien"]: a["source"] for a in donnees["actus"]}
    liens = [redac.get("une", {}).get("lien")] + [b.get("lien") for k in ("breves", "a_venir", "matos") for b in redac.get(k, [])]
    compte = {}
    for l in liens:
        if l in media:
            compte[media[l]] = compte.get(media[l], 0) + 1
    return [m for m, n in compte.items() if n > 2]


def rediger(cfg, donnees, evts=()):
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    entree = {"actus": donnees["actus"], "resultats": donnees["resultats"],
              "calendrier": [{k: e[k] for k in ("date", "heure", "discipline", "affiche", "evenement")} for e in evts], "media_max": 2}
    msg = "Voici les données de la semaine (JSON). Rédige le numéro selon tes règles.\n\n" + json.dumps(entree, ensure_ascii=False)
    for essai in range(2):
        r = client.messages.create(model=cfg["claude"]["model_redaction"], max_tokens=cfg["claude"]["max_tokens"],
                                   system=PROMPT, messages=[{"role": "user", "content": msg}])
        texte = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        m = re.search(r"\{.*\}", texte, re.S)
        try:
            out = json.loads(m.group(0))
        except Exception:
            msg += "\n\nTa réponse précédente n'était pas un JSON valide. Réponds uniquement avec l'objet JSON."
            continue
        trop = medias_en_trop(out, donnees)
        if not trop or essai == 1:
            return out
        msg += f"\n\nTa réponse utilise plus de 2 actus de : {', '.join(trop)}. Recommence en respectant la règle des 2 actus maximum par média."
    raise RuntimeError("Claude n'a pas renvoyé de JSON valide")
