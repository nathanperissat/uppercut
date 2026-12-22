"""Carrousels Instagram / TikTok (mode photo) aux couleurs d'Uppercut, à partir des `posts_reseaux` de redaction.json.

  cd site && python -m pipeline.carrousel ../semaines/AAAA-MM-JJ/reseaux.json   # skill uppercut-carrousels
  (run.py l'appelle aussi si la rédaction contient des posts_reseaux)

Sortie : <dossier>/reseaux/postK/slide1.png … slideN.png (3 à 6 slides) + legende.txt (texte du post, source, hashtags).
Format 1080 x 1350 (4:5) : accepté tel quel par Instagram et Facebook, on publie le même carrousel sur les deux.
Slide 1 : photo + question. Photos UNIQUEMENT depuis data/photos-reseaux/ (nos photos ou banques libres type Pexels/Unsplash,
nommées par discipline : boxe-01.jpg, mma-02.jpg, muay-01.jpg, autre-01.jpg…). Jamais de photo de presse ni de combattant (règle n°3).
Sans photo disponible, la slide 1 reste typographique.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
LOGO = ROOT / "assets" / "logo" / "logo-email.png"
W, H, M = 1080, 1350, 96
LIME, BG, CARD, GREY, WHITE, DARK = "#B8F529", "#14151B", "#2E2E37", "#8C8C8C", "#FFFFFF", "#14151B"
MOT_CLE = "UPPERCUT"
SITE = "uppercut.synervo.fr"
PHOTOS = ROOT / "data" / "photos-reseaux"
CTA_TITRE = "Le récap complet chaque lundi par newsletter"
HASHTAGS = "#mma #boxe #muaythai #sportsdecombat #kickboxing #sacdefrappe #uppercut"


def police(poids, taille):
    return ImageFont.truetype(str(FONTS / f"Outfit_{ {400: '400Regular', 600: '600SemiBold', 700: '700Bold'}[poids] }.ttf"), taille)


def couper(d, texte, f, largeur):
    lignes = []
    # espaces insécables avant ? ! : ; (typographie française, évite une ponctuation seule en fin de slide)
    for sig in "?!:;»":
        texte = texte.replace(" " + sig, "\u00a0" + sig)
    texte = texte.replace("« ", "«\u00a0")
    for para in texte.split("\n"):
        mots, cur = [m for m in para.split(" ") if m], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=f) <= largeur:
                cur = test
            else:
                if cur:
                    lignes.append(cur)
                cur = m
        lignes.append(cur)
    return lignes


def bloc(d, texte, poids, taille_max, taille_min, largeur, hauteur_max, interligne=1.18):
    """Plus grande taille de police pour laquelle le texte tient dans la zone."""
    for t in range(taille_max, taille_min - 1, -4):
        f = police(poids, t)
        lignes = couper(d, texte, f, largeur)
        if len(lignes) * t * interligne <= hauteur_max:
            return f, lignes, int(t * interligne)
    f = police(poids, taille_min)
    return f, couper(d, texte, f, largeur), int(taille_min * interligne)


def ecrire(d, x, y, lignes, f, pas, couleur):
    for l in lignes:
        d.text((x, y), l, font=f, fill=couleur)
        y += pas
    return y


def pied(img, d, i, n, fond_clair=False):
    coul = DARK if fond_clair else GREY
    logo = Image.open(LOGO).convert("RGBA").resize((64, 64))
    img.paste(logo, (M, H - M - 52), logo)
    d.text((M + 84, H - M - 40), SITE, font=police(600, 30), fill=coul)
    txt = f"{i}/{n}"
    d.text((W - M - d.textlength(txt, font=police(600, 30)), H - M - 40), txt, font=police(600, 30), fill=coul)


def choisir_photo(post, k, graine=""):
    """Photo imposée (post["photo"]) ou, à défaut, une photo de la discipline du post (post["tag"]), sinon n'importe laquelle."""
    if not PHOTOS.is_dir():
        return None
    toutes = sorted(f for f in PHOTOS.iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
    if post.get("photo") and (PHOTOS / post["photo"]).is_file():
        return PHOTOS / post["photo"]
    tag = (post.get("tag") or "").lower()
    choix = [f for f in toutes if f.name.lower().startswith(tag + "-")] if tag else []
    choix = choix or toutes
    if not choix:
        return None
    return choix[(sum(map(ord, graine)) + k) % len(choix)]  # rotation d'une semaine à l'autre


def fond_photo(chemin):
    """Photo recadrée en 1080x1350, assombrie vers le bas pour que la question reste lisible."""
    im = Image.open(chemin).convert("RGB")
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 3
    im = im.crop((x, y, x + W, y + H))
    voile = Image.new("L", (1, H))
    for j in range(H):
        t = j / H
        voile.putpixel((0, j), int(255 * (0.25 + 0.7 * max(0.0, (t - 0.25) / 0.75) ** 1.2)) if t > 0.25 else int(255 * 0.25))
    voile = voile.resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), BG), im, voile)


def slide(texte, i, n, numero, photo=None):
    fond_clair = i == n
    img = Image.new("RGB", (W, H), LIME if fond_clair else BG)
    d = ImageDraw.Draw(img)
    largeur, haut, bas = W - 2 * M, M + 70, H - M - 110
    if i == 1 and photo:
        img = fond_photo(photo)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((M - 18, M - 12, M + 18 + d.textlength(f"UPPERCUT · N°{numero}" if numero else "UPPERCUT", font=police(600, 32)), M + 50), radius=12, fill=BG)
        d.text((M, M), f"UPPERCUT · N°{numero}" if numero else "UPPERCUT", font=police(600, 32), fill=LIME)
        f, lignes, pas = bloc(d, texte, 700, 96, 52, largeur, 430)
        y = bas - 90 - len(lignes) * pas
        ecrire(d, M, y, lignes, f, pas, WHITE)
        d.text((M, bas - 60), "Swipe →", font=police(600, 40), fill=LIME)
    elif i == 1:
        d.text((M, M), f"UPPERCUT · N°{numero}" if numero else "UPPERCUT", font=police(600, 32), fill=LIME)
        f, lignes, pas = bloc(d, texte, 700, 104, 56, largeur, bas - haut - 120)
        y = haut + (bas - haut - 120 - len(lignes) * pas) // 2
        ecrire(d, M, y, lignes, f, pas, WHITE)
        d.text((M, bas - 60), "Swipe →", font=police(600, 40), fill=LIME)
    elif fond_clair:
        d.text((M, M), "CHAQUE LUNDI, 7H", font=police(600, 32), fill=DARK)
        f, lignes, pas = bloc(d, CTA_TITRE, 700, 84, 48, largeur, 420)
        y = ecrire(d, M, haut + 60, lignes, f, pas, DARK) + 70
        d.rounded_rectangle((M, y, W - M, y + 250), radius=36, fill=DARK)
        d.text((M + 44, y + 40), "Commente", font=police(600, 44), fill=WHITE)
        d.text((M + 44, y + 98), MOT_CLE, font=police(700, 96), fill=LIME)
        y += 300
        f2, l2, p2 = bloc(d, "et on t'envoie le lien d'inscription en message privé. C'est gratuit.", 600, 44, 32, largeur, 200)
        ecrire(d, M, y, l2, f2, p2, DARK)
    else:
        sac = texte.lower().startswith("sur ton sac")
        if sac:
            texte = texte.split(":", 1)[1].strip() if ":" in texte else texte
            texte = texte[:1].upper() + texte[1:]
            d.text((M, M), "SUR TON SAC", font=police(700, 40), fill=LIME)
        else:
            d.rectangle((M, M + 8, M + 90, M + 16), fill=LIME)
        f, lignes, pas = bloc(d, texte, 600, 76, 40, largeur, bas - haut)
        y = haut + (bas - haut - len(lignes) * pas) // 3
        ecrire(d, M, y, lignes, f, pas, WHITE)
    pied(img, d, i, n, fond_clair)
    return img


def legende(post, donnees):
    src = ""
    if post.get("lien") and donnees:
        a = next((x for x in donnees.get("actus", []) if x.get("lien") == post["lien"]), None)
        if a:
            src = f"Source : {a['source']}, « {a['titre']} »"
    if post.get("lien") and not src:
        src = "Source : [À COMPLÉTER : média + titre de l'article]"
    lignes = [post["slides"][0], "",
              f"Le récap complet des sports de combat chaque lundi par newsletter (gratuit). Commente {MOT_CLE} et on t'envoie le lien en message privé.",
              "", src, "", HASHTAGS]
    return "\n".join(l for l in lignes if l is not None).replace("\n\n\n", "\n\n")


def generer(posts, dossier, numero=None, donnees=None, graine=""):
    """Chaque post : 1 question + 1 à 4 slides d'infos (selon la matière) + la slide d'appel, soit 3 à 6 slides.
    La slide d'appel est ajoutée ici : si la rédaction l'a déjà écrite (texte contenant « Uppercut » ou « newsletter »), on la remplace."""
    sortie = Path(dossier) / "reseaux"
    for k, post in enumerate(posts, 1):
        slides = [t for t in post.get("slides", []) if t and t.strip()]
        if slides and len(slides) > 1 and any(m in slides[-1].lower() for m in ("uppercut", "newsletter", "récap")):
            slides = slides[:-1]
        if len(slides) < 2:
            continue
        slides = slides[:5] + [CTA_TITRE]          # 3 à 6 slides au total
        p = sortie / f"post{k}"
        p.mkdir(parents=True, exist_ok=True)
        photo = choisir_photo(post, k, graine)
        for i, t in enumerate(slides, 1):
            slide(t, i, len(slides), numero, photo if i == 1 else None).save(p / f"slide{i}.png")
        (p / "legende.txt").write_text(legende(post, donnees) + (f"\n\n[Photo : {photo.name}]" if photo else ""), encoding="utf-8")
    return sortie


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    f = Path(sys.argv[1])
    r = json.loads(f.read_text(encoding="utf-8"))
    d = f.parent / "donnees.json"   # pour retrouver média + titre exact de la source dans la légende
    donnees = json.loads(d.read_text(encoding="utf-8")) if d.is_file() else None
    print(generer(r.get("posts_reseaux", []), f.parent, r.get("numero"), donnees, graine=str(r.get("date", ""))))
