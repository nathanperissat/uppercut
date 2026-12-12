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

## Calendrier (mis à jour le 12/12)
- Source unique : `data/calendrier.csv` (colonnes date AAAA-MM-JJ, heure 20h00 ou vide, affiche, evenement, discipline, diffuseur, source).
- Le dimanche, Claude ajoute au CSV les combats à venir repérés dans les médias (avec l'URL en colonne `source`). Nathan ajoute les galas qu'il connaît et vérifie heures et diffuseurs.
- L'e-mail affiche les combats des 14 jours qui suivent le numéro (8 max). La page /calendrier affiche tous les combats à venir (4 mois), via `assets/calendrier.json`.
- Après chaque génération : uploader `assets/calendrier.json` sur GitHub (Add file > Upload files, dossier assets).

## Sondage (Tally, gratuit)
- Un formulaire Tally par semaine, obtenu en dupliquant le modèle « Uppercut – Sondage (modèle) ».
- Le modèle contient : un champ caché `choix`, un bloc « Choix multiple » dont l'option « Default answer » est réglée sur le champ caché `choix`, et un message de fin.
- Chaque dimanche : dupliquer le modèle, saisir la question et les choix (texte IDENTIQUE à `data/sondage.json`, accents et ponctuation compris), publier, coller le lien `https://tally.so/r/XXXX` dans `tally_url`.
- Dans l'e-mail, chaque réponse ouvre le formulaire avec ce choix déjà coché : le lecteur clique sur « Envoyer ».
- Résultat : Tally > le formulaire > onglet Summary (pourcentages). Le reporter dans `resultat_precedent` du numéro suivant.
- Aucune donnée personnelle transmise (pas d'e-mail dans l'URL) : vote anonyme.

## Partage
- Boutons WhatsApp et e-mail préremplis vers uppercut.synervo.fr/?source=partage-whatsapp ou partage-mail.
- Les inscrits venus par partage sont visibles dans Brevo via l'attribut SOURCE.
