#!/usr/bin/env python3
"""Crée un devis interactif June Content Studio à partir d'un fichier JSON.

Usage :
    python3 creer_devis.py <devis.json> [--repo /home/user/JUNE] [--sortie <dossier>] [--sans-vercel]

- Lit le modèle (assets/modele-devis.html) et les infos fixes du studio (assets/studio.json).
- Vérifie le JSON (prix, options, idées) et s'arrête avec un message clair s'il manque quelque chose.
- Numérote le devis automatiquement (JCS-AAAA-NNN suivant) si "numero" est absent.
- Écrit <repo>/devis-<slug>/index.html (logo du client intégré dans la page).
- Ajoute la route Vercel (par défaut /devis-<slug>) dans <repo>/vercel.json.
- Affiche le récapitulatif des montants pour le relire avec June.
"""
import argparse, base64, datetime, glob, io, json, os, re, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ICI, "..", "assets")


def stop(msg):
    sys.exit(f"ERREUR : {msg}")


def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def eur(n):
    s = f"{n:,.2f}".replace(",", " ").replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def prochain_numero(repo, prefixe, annee, exclure):
    vus = []
    for f in glob.glob(os.path.join(repo, "*", "index.html")):
        if os.path.abspath(os.path.dirname(f)) == os.path.abspath(exclure):
            continue
        vus += [int(n) for n in re.findall(rf"{prefixe}-{annee}-(\d{{3}})", open(f, encoding="utf-8").read())]
    return f"{prefixe}-{annee}-{(max(vus) + 1 if vus else 1):03d}"


def logo_data_uri(chemin, rond):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        stop("Pillow manque (pip install pillow).")
    im = Image.open(chemin).convert("RGBA")
    w, h = im.size
    c = min(w, h)
    im = im.crop(((w - c) // 2, (h - c) // 2, (w - c) // 2 + c, (h - c) // 2 + c)).resize((220, 220), Image.LANCZOS)
    if rond:
        m = Image.new("L", (220, 220), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 219, 219), fill=255)
        im.putalpha(Image.composite(im.getchannel("A"), m, m))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def verifier(cfg):
    for k in ("client", "options", "sous_titre", "intro_formules"):
        if not cfg.get(k):
            stop(f"le champ « {k} » est vide ou absent.")
    if not cfg["client"].get("nom"):
        stop("client.nom manque.")
    if not 1 <= len(cfg["options"]) <= 3:
        stop("il faut entre 1 et 3 formules.")
    for i, o in enumerate(cfg["options"], 1):
        for k in ("titre", "pour", "lignes"):
            if not o.get(k):
                stop(f"formule {i} : « {k} » manque.")
        if len(cfg["options"]) > 1 and not o.get("bouton"):
            stop(f"formule {i} : « bouton » manque (texte court du sélecteur, ex. « 4 réels »).")
        payant = 0
        for l in o["lignes"]:
            if not l.get("d"):
                stop(f"formule {i} : une ligne n'a pas de description (« d »).")
            if l.get("inclus") and l.get("offert"):
                stop(f"formule {i}, « {l['d']} » : une ligne est soit incluse, soit offerte, pas les deux.")
            if l.get("offert") and not isinstance(l.get("p"), (int, float)):
                stop(f"formule {i}, « {l['d']} » : une ligne offerte doit avoir sa valeur « p » (affichée barrée).")
            if not l.get("inclus") and not l.get("offert"):
                if not isinstance(l.get("p"), (int, float)) or l["p"] <= 0:
                    stop(f"formule {i}, « {l['d']} » : prix « p » manquant ou nul (mettre inclus/offert sinon).")
                payant += 1
        if not payant:
            stop(f"formule {i} : aucune ligne payante.")
    for j, d in enumerate(cfg.get("idees", []), 1):
        if not d.get("p") or not (d.get("ref") or d.get("url")):
            stop(f"idée {j} : il faut une explication (« p ») et un lien (« ref » ou « url »).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--repo", default=os.getcwd())
    ap.add_argument("--sortie")
    ap.add_argument("--sans-vercel", action="store_true")
    a = ap.parse_args()

    cfg = json.load(open(a.config, encoding="utf-8"))
    studio = json.load(open(os.path.join(ASSETS, "studio.json"), encoding="utf-8"))
    verifier(cfg)

    slug = cfg.get("slug") or slugify(cfg["client"]["nom"])
    sortie = a.sortie or os.path.join(a.repo, f"devis-{slug}")
    date = cfg.get("date") or datetime.date.today().strftime("%d/%m/%Y")
    annee = date[-4:]
    existant = os.path.join(sortie, "index.html")
    deja = re.findall(rf"{studio['prefixe_numero']}-\d{{4}}-\d{{3}}", open(existant, encoding="utf-8").read()) if os.path.exists(existant) else []
    numero = cfg.get("numero") or (deja[0] if deja else prochain_numero(a.repo, studio["prefixe_numero"], annee, sortie))
    if not cfg.get("numero") or not cfg.get("date"):  # on fige numéro et date dans le JSON pour les prochaines modifications
        cfg["numero"], cfg["date"] = numero, date
        json.dump(cfg, open(a.config, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    route = cfg.get("route") or f"/devis-{slug}"
    textes = dict(studio["textes_par_defaut"])
    for k in ("conditions", "intro_idees", "validation", "merci", "intro_moodboard"):
        if cfg.get(k):
            textes[k] = cfg[k]
    textes["sous_titre"] = cfg["sous_titre"]
    textes["intro_formules"] = cfg["intro_formules"]

    js = {
        "EMAIL": studio["email"],
        "DEVIS": {"numero": numero, "date": date, "validite": cfg.get("validite_jours", studio["validite_jours"])},
        "EMETTEUR": studio["emetteur"], "TVA": studio["tva"], "ACOMPTE": studio["acompte"],
        "PAIEMENT": studio["paiement"], "BANQUE": studio["banque"],
        "CLIENT": {"nom": cfg["client"]["nom"], "adresse": cfg["client"].get("adresse", [])},
        "TEXTES": textes,
        "OPTIONS": [{**o, "lignes": [{"q": "", "s": "", "p": 0, **l} for l in o["lignes"]]} for o in cfg["options"]],
        "OPTION_PAR_DEFAUT": cfg.get("option_par_defaut", len(cfg["options"])),
        "MOOD": cfg.get("moodboard", []), "IDEES": cfg.get("idees", []),
        "LIEN_PROPOSITION": cfg.get("lien_proposition", ""),
    }

    nom = esc(cfg["client"]["nom"])
    if cfg.get("logo"):
        chemin = cfg["logo"] if os.path.isabs(cfg["logo"]) else os.path.join(a.repo, cfg["logo"])
        if not os.path.exists(chemin):
            stop(f"logo introuvable : {chemin}")
        uri = logo_data_uri(chemin, cfg.get("logo_rond", True))
        logo_html, favicon = f'<img class="ws" src="{uri}" alt="{nom}">', f'<link rel="icon" href="{uri}">'
    else:
        logo_html, favicon = f'<div class="ws ws-txt">{nom}</div>', ""

    html = open(os.path.join(ASSETS, "modele-devis.html"), encoding="utf-8").read()
    html = (html.replace("{{TITRE_PAGE}}", f"Devis {nom} · June Content Studio")
                .replace("{{FAVICON}}", favicon).replace("{{LOGO_CLIENT}}", logo_html)
                .replace("{{CONFIG_JSON}}", json.dumps(js, ensure_ascii=False).replace("</", "<\\/")))
    assert "{{" not in html, "un repère du modèle n'a pas été remplacé"
    os.makedirs(sortie, exist_ok=True)
    open(os.path.join(sortie, "index.html"), "w", encoding="utf-8").write(html)

    if not a.sans_vercel:
        vp = os.path.join(a.repo, "vercel.json")
        v = json.load(open(vp)) if os.path.exists(vp) else {"rewrites": []}
        dest = "/" + os.path.relpath(os.path.join(sortie, "index.html"), a.repo).replace(os.sep, "/")
        autre = [r for r in v["rewrites"] if r["source"] == route and not r.get("has") and r["destination"] != dest]
        if autre:
            stop(f"la route {route} existe déjà vers {autre[0]['destination']} : choisir une autre « route ».")
        if not any(r["source"] == route and r["destination"] == dest for r in v["rewrites"]):
            v["rewrites"].append({"source": route, "destination": dest})
            json.dump(v, open(vp, "w"), ensure_ascii=False, indent=2)

    print(f"Devis {numero} pour {cfg['client']['nom']} → {os.path.join(sortie, 'index.html')}")
    print(f"Lien : https://june-six-sandy.vercel.app{route}")
    for i, o in enumerate(cfg["options"], 1):
        ht = sum(l["p"] for l in o["lignes"] if not l.get("inclus") and not l.get("offert"))
        ttc = round(ht * (1 + studio["tva"]), 2)
        ac = round(ttc * studio["acompte"], 2)
        print(f"  Formule {i} « {o['titre']} » ({o['pour']}) : {eur(ht)} HT · {eur(ttc)} TTC · acompte {eur(ac)} · solde {eur(round(ttc - ac, 2))}")


if __name__ == "__main__":
    main()
