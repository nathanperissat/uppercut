"""Rédaction par Claude : Une, brèves, objet, posts réseaux. Les résultats et le programme ne passent PAS par l'IA."""
import json, os, re
from pathlib import Path

PROMPT = (Path(__file__).parent / "prompts" / "style_uppercut.md").read_text(encoding="utf-8")


def rediger(cfg, donnees):
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    entree = {"actus": donnees["actus"], "resultats": donnees["resultats"],
              "programme": donnees["programme_mma"] + donnees["programme_manuel"]}
    msg = "Voici les données de la semaine (JSON). Rédige le numéro selon tes règles.\n\n" + json.dumps(entree, ensure_ascii=False)
    for essai in range(2):
        r = client.messages.create(model=cfg["claude"]["model_redaction"], max_tokens=cfg["claude"]["max_tokens"],
                                   system=PROMPT, messages=[{"role": "user", "content": msg}])
        texte = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        m = re.search(r"\{.*\}", texte, re.S)
        try:
            return json.loads(m.group(0))
        except Exception:
            msg += "\n\nTa réponse précédente n'était pas un JSON valide. Réponds uniquement avec l'objet JSON."
    raise RuntimeError("Claude n'a pas renvoyé de JSON valide")
