# Charte éditoriale Uppercut

À respecter dans **chaque numéro**, chaque post réseaux et chaque page du site.
Les règles sont inscrites dans le prompt de l'IA (`prompts/style_uppercut.md`) et vérifiées par le script (`controle.py`).
La relecture humaine du lundi reste obligatoire : le script signale, l'équipe décide.

| # | Règle | Comment c'est appliqué | Vérifié automatiquement |
|---|---|---|---|
| 1 | **Toujours citer la source** : nom du média, titre de l'article, lien | Le média et le titre exact sont repris des données collectées (jamais écrits par l'IA) et affichés sous la Une et chaque brève | Lien absent des articles collectés → signalé `[Source]` |
| 2 | **Nos propres mots**, pas de paragraphes repris | Prompt : reformulation obligatoire, 5 mots consécutifs max identiques à la source ; brèves de 2 phrases | Passage de 8 mots identique à la source → `[Reformulation]` |
| 3 | **Aucune photo ou illustration** des médias sans licence | Newsletter et posts réseaux sans image de média ; visuels maison (charte Synervo) uniquement | Image hébergée hors synervo.fr → `[Images]` |
| 4 | **Prudence** : pas de diffamation, d'info trompeuse ni d'accusation non vérifiée | Prompt : conditionnel et attribution à la source pour toute accusation, enquête, dopage, plainte, rumeur ; sujets mal sourcés écartés | Mots sensibles et noms propres absents des sources → `[Prudence]` |
| 5 | **RGPD et prospection** : consentement, identification de l'expéditeur, désinscription | Case de consentement non pré-cochée sur le site, expéditeur nathan@synervo.fr, éditeurs nommés en pied de mail, lien de désinscription Brevo dans chaque envoi | Absence du lien de désinscription ou de l'éditeur → `[RGPD]` |
| 6 | **1 ou 2 articles maximum par média** et par numéro | Prompt + nouvel essai automatique si la règle n'est pas respectée | Plus de 2 articles d'un média → `[Diversité]` |

## Relecture du lundi (checklist)
- [ ] Tous les points du rapport GitHub sont traités.
- [ ] Chaque info de la Une et des brèves se retrouve dans l'article cité (ouvrir les liens).
- [ ] Rien ne ressemble à un copier-coller de l'article.
- [ ] Aucune accusation présentée comme un fait ; conditionnel + source pour tout sujet sensible.
- [ ] Pas plus de 2 articles d'un même média.
- [ ] Intro écrite à la main, signature présente.
- [ ] Aperçu de l'e-mail : lien de désinscription et pied de page présents.

En cas de doute sur un sujet : on ne le publie pas.
