"""Met à jour la page /calendrier sans générer de numéro : data/calendrier.csv -> assets/calendrier.json.
Usage (dossier site/) : python -m pipeline.maj_calendrier
Le calendrier est tenu par Claude (recherche des combats, heures de Paris, diffuseurs, source par ligne)."""
import csv, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo
import yaml
from . import calendrier

ROOT = Path(__file__).parent


def main(horizon=120):
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    auj = dt.datetime.now(ZoneInfo(cfg["timezone"])).date()
    lignes = []
    with open(ROOT.parent / "data" / "calendrier.csv", encoding="utf-8") as f:
        for l in csv.DictReader(f):
            try:
                d = dt.date.fromisoformat(l["date"].strip())
            except Exception:
                continue
            if auj <= d <= auj + dt.timedelta(days=horizon):
                lignes.append(l | {"date": d.isoformat()})
    evts = calendrier.evenements(cfg, {"programme_mma": [], "programme_manuel": lignes})
    calendrier.ecrire_json(evts)
    print(f"{len(evts)} combats publiés dans assets/calendrier.json")


if __name__ == "__main__":
    main()
