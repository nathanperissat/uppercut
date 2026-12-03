# Pipeline Uppercut (v0)

Chaque **dimanche à 18h** (heure d'hiver), GitHub Actions :
1. **collecte** les résultats et le programme MMA (API-Sports), le calendrier manuel (`data/calendrier.csv`), les actus RSS et les contenus manuels (`data/`) ;
2. fait **rédiger** l'objet, la Une, les brèves et 3 posts réseaux par Claude. Les résultats et le programme ne passent pas par l'IA : ils sont affichés tels que fournis par les données ;
3. **contrôle** le texte : liens présents dans les sources, noms propres retrouvés dans les sources, longueur, liens qui répondent ;
4. crée un **brouillon** dans Brevo (jamais d'envoi automatique) et écrit le rapport dans l'onglet Actions.

**Lundi matin (15–20 min)** : lire le rapport dans GitHub > Actions, ouvrir le brouillon Brevo, écrire l'intro, corriger, envoyer. Ensuite, lancer le workflow **« Publier le numéro envoyé »** pour mettre la version web en ligne (`/numeros/dernier`).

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
- Sur GitHub : Actions > « Uppercut — brouillon hebdo » > Run workflow (case « sans Brevo » cochée par défaut) : rien n'est créé dans Brevo, le brouillon est enregistré dans `_brouillon/` (non publié sur le site).
- En local : `python -m pipeline.run --demo` (données fictives, aucun appel externe).

## À valider au premier vrai lancement
- Format exact des réponses de l'API MMA (code défensif, champs à confirmer).
- Les flux RSS (ajouter des médias francophones qui proposent un flux).
