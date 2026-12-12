# Mode abonnement : rédaction par Claude dans le projet (aucun crédit API)

L'abonnement Claude ne couvre pas l'API. Pour ne rien payer en plus, la rédaction se fait **dans le projet Claude « Capteur SYNERVO »**, pas dans GitHub.
Le workflow GitHub « générer la newsletter » n'est plus utilisé (il ne se lance jamais tout seul).

## Chaque semaine

**Avant dimanche (Nathan, 15 min)**, dans le dossier `site/data/` :
- `calendrier.csv` : galas boxe / muay / K1 / FR des 2 semaines à venir ;
- `intro.md` : 2–3 lignes écrites à la main (ou à écrire pendant la relecture) ;
- `labo.md` : coulisses Synervo (facultatif).

**Dimanche (Nathan → Claude)** : dans le projet, écrire :
> Génère le numéro Uppercut de la semaine.

**Claude** :
1. lit les flux des médias de `config.yaml` (titres, résumés, liens) et repère les résultats du week-end et les combats à venir ;
2. prépare `semaines/AAAA-MM-JJ/donnees.json` et rédige `semaines/AAAA-MM-JJ/redaction.json` selon `prompts/style_uppercut.md` et `CHARTE_EDITORIALE.md` ;
3. lance `python -m pipeline.run --hors-api semaines/AAAA-MM-JJ` : contrôles de la charte + assemblage ;
4. dépose `site/_brouillon/email.html`, `web.html`, `rapport.json` et `site/assets/calendrier.json`, et montre l'aperçu et les points à vérifier.

**Relecture (Nathan, 20 min)** : demander les corrections dans le chat, puis :
1. Brevo > Campagnes > Créer > **éditeur HTML (coller votre code)** > coller `site/_brouillon/email.html` ;
2. objet et texte d'aperçu : ceux de `rapport.json` ; liste « Uppercut » ; nom de campagne **« Uppercut n°X — date »** (doit commencer par « Uppercut ») ;
3. envoyer un test, puis **Programmer → lundi 7h00**.

**Après la relecture** : envoyer sur GitHub `assets/calendrier.json` (page /calendrier) et `_brouillon/rapport.json`.

**Lundi 9h30 (automatique, gratuit)** : le workflow « publier » retrouve la campagne envoyée dans Brevo et met sa version web en ligne sur `/numeros/dernier`.
