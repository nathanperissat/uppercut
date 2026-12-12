# Uppercut by Synervo — Sprint 0 (28/11 → 13/12/2026)

Newsletter hebdo du lundi. Plan complet : doc projet `PLAN_NEWSLETTER.md`.
Domaine : synervo.fr (Squarespace).

## Arborescence
```
Newsletter Uppercut/
├── site/                     ← contenu du dépôt GitHub nathanperissat/uppercut (= le site)
│   ├── _config.yml           réglages GitHub Pages (Jekyll) : dossiers non publiés
│   ├── pages/                une page = un fichier ; l'adresse est indiquée en tête (permalink)
│   │   ├── accueil.html          → /
│   │   ├── articles.html         → /articles
│   │   ├── partenaires.html      → /partenaires
│   │   ├── merci.html            → /merci (après confirmation Brevo)
│   │   ├── mentions-legales.html → /mentions-legales
│   │   ├── confidentialite.html  → /confidentialite
│   │   ├── 404.html              → page introuvable
│   │   └── redirection-accueil.html → /accueil redirige vers /
│   ├── assets/               style.css, fonts/, logo/
│   ├── numeros/              numéros en ligne : dernier.html (/numeros/dernier), AAAA-MM-JJ.html
│   ├── pipeline/             script hebdo (non publié) — voir pipeline/README.md
│   └── data/                 contenus manuels de la semaine (non publié)
├── workflows-github/         2 fichiers à créer dans GitHub sous .github/workflows/ (dossier protégé, non copiable automatiquement)
├── templates/                e-mails Brevo : double-optin.html, bienvenue.html
├── numeros-manuels/          numéros écrits à la main pour calibrer le style
└── archive/                  anciennes versions
```

**Ajouter une page** : créer `site/pages/nom.html` qui commence par
```
---
permalink: /nom
---
```
et utiliser des chemins absolus (`/assets/style.css`, `/assets/logo/...`).

## Checklist Sprint 0

### À faire par Nathan (comptes, accès, DNS : je ne peux pas créer de comptes ni saisir tes identifiants)
- [ ] **INPI** : vérifier « Uppercut » sur data.inpi.fr, classes 41 (publication, divertissement) et 9/28 si on y associe le capteur plus tard.
- [x] **Brevo** : compte gratuit créé.
- [ ] **Expéditeur** : « Nathan d'Uppercut » <nathan@synervo.fr>, réponses vers `uppercut@synervo.fr`. Redirections à créer vers les Gmail. Il faut une adresse capable de recevoir les réponses : soit une redirection e-mail si Squarespace la propose sur ton domaine, soit une boîte mail. À vérifier dans Squarespace > Domaines > synervo.fr > Email.
- [x] **Authentifier synervo.fr dans Brevo** (fait le 28/11 : bloc « Sécurité des e-mails » de Squarespace supprimé, enregistrements Brevo ajoutés) (Expéditeurs, domaines et IP > Domaines) :
  - essayer d'abord « Authentifier automatiquement » ;
  - sinon, ajouter à la main dans Squarespace > Domaines > synervo.fr > DNS : le code Brevo (TXT), les enregistrements DKIM et l'enregistrement DMARC ;
  - attendre la propagation, puis cliquer sur « Vérifier » dans Brevo.
- [ ] **Brevo > Contacts** : créer la liste « Uppercut » et les attributs SPORT, NIVEAU, SAC_DOMICILE, FREQUENCE, OS, PRIX_OK, BETA, SOURCE.
- [ ] **Brevo > Formulaires** : formulaire d'inscription avec double opt-in. Il comprend l'e-mail, le sport principal, une case non pré-cochée « J'accepte de recevoir Uppercut (actus combat + nouveautés du capteur Synervo) », une case « J'ai 15 ans ou plus » et un champ caché SOURCE.
- [ ] **Clé API Brevo** : la générer et la garder pour toi. Elle ira dans les secrets GitHub, jamais dans le code ni dans le chat.
- [ ] **GitHub** : créer un dépôt public `uppercut` pour l'archive web et la landing.
- [ ] **DNS** : ajouter `uppercut.synervo.fr` → CNAME vers `<ton-pseudo>.github.io`.
- [ ] **Réseaux** : réserver @uppercut… (ou @uppercut.synervo) sur Instagram et TikTok.
- [ ] **Clé API-Sports** (gratuite) et **clé API Claude** : les garder pour les secrets GitHub.
- [ ] **Logo** : exporter le logo en PNG (les e-mails n'affichent pas le SVG).

### À faire ensemble / par Claude
- [x] Template e-mail aux couleurs de la charte.
- [x] Prompt de style v0.
- [ ] Rédiger les 3 numéros manuels (Nathan), puis calibrer le prompt.
- [ ] Landing page + archive web (GitHub Pages).
- [ ] Script v0 : collecte (API MMA, Sheet, RSS) → rédaction → contrôle → brouillon Brevo.
- [ ] Banque des 12 premiers tutos (à faire valider par un coach).
- [ ] Mentions légales et politique de confidentialité.
- [ ] N°0 envoyé à 20–30 proches.

## À la création de la société
- [ ] Mettre à jour `site/mentions-legales.html` et `site/confidentialite.html` : raison sociale, forme, capital, SIREN/RCS, adresse du siège, directeur de publication.
- [ ] Remplacer l'adresse de contact `synervo.app@gmail.com` si une adresse @synervo.fr est créée.
