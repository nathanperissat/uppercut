# Pipeline Uppercut (v0)

## Fonctionnement hebdomadaire (mode contrôle)

**Dimanche — générer (toi, 1 clic)** : GitHub > Actions > « Uppercut — générer la newsletter » > **Run workflow**.
Le script :
1. **collecte** les résultats de la semaine et le programme MMA (API-Sports), le calendrier manuel (`data/calendrier.csv`), les actus RSS (La Sueur, Sherdog, BBC Sport) et les contenus manuels (`data/`) ;
2. fait **rédiger** par Claude le **récap de la semaine** (Une + brèves) et **ce qui arrive** (avant les combats, côté matos si une actu existe), selon la charte (`CHARTE_EDITORIALE.md`). Résultats et calendrier ne passent pas par l'IA ;
3. **contrôle** le texte (sources, reformulation, prudence, 2 articles max par média, RGPD) ;
4. crée un **brouillon dans Brevo** (rien n'est envoyé) et met à jour le calendrier interactif du site (`/calendrier`).

**Dimanche — relire et valider (toi, 20 min)** : lire le résumé du run (points à vérifier), ouvrir le brouillon dans Brevo > Campagnes, écrire l'intro, corriger, puis **Programmer → lundi 7h00**. Sans cette action, rien ne part.

**Lundi 9h30 — automatique** : si Brevo a bien envoyé la campagne, la version web du numéro envoyé (avec tes corrections) est publiée sur `/numeros/dernier`. Sinon, rien ne se passe.

Tutos désactivés pour l'instant (`rubriques.tuto: false` dans `config.yaml`).

## À remplir chaque semaine (dans GitHub, crayon ✏️ sur le fichier)
| Fichier | Quoi | Quand |
|---|---|---|
| `data/intro.md` | 2–3 lignes écrites à la main (sinon à écrire dans Brevo) | avant dimanche 18h |
| `data/calendrier.csv` | galas boxe / muay / K1 / FR des 2 semaines à venir | 10 min/sem |
| `data/labo.md` | coulisses Synervo (facultatif) | avant dimanche |
| `data/tutos.json` | fiches validées par un coach (`valide_par` rempli) | stock d'avance |
| `data/stats.json` | un chiffre sourcé | stock d'avance |
| `data/sondage.json` | question + choix + lien Tally | chaque semaine |

## Réglages
- `pipeline/config.yaml` : **`brevo.list_id` à renseigner**, flux RSS, modèle Claude.
- Secrets GitHub : `ANTHROPIC_API_KEY`, `BREVO_API_KEY`, `APISPORTS_KEY`.

## Tester
- Sur GitHub : Actions > « Uppercut — générer la newsletter » > Run workflow en **décochant** « Créer le brouillon dans Brevo » : simple aperçu dans `_brouillon/web.html` (non publié).
- En local : `python -m pipeline.run --demo` (données fictives, aucun appel externe).

## À valider au premier vrai lancement
- Format exact des réponses de l'API MMA (code défensif, champs à confirmer).
- Les flux RSS (ajouter des médias francophones qui proposent un flux).
