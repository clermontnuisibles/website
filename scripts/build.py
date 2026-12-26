#!/usr/bin/env python3
"""Fabrique toutes les pages publiques de clermont-nuisibles.fr.

Usage : python3 scripts/build.py
Les textes sont dans contenu/ (un fichier .md par page), les réglages dans contenu/site.json,
les avis dans contenu/avis.json. Le résultat est écrit dans src/, le dossier mis en ligne.
Aucune dépendance : Python 3 suffit.
"""
import hashlib, html, json, re, unicodedata
from pathlib import Path
from urllib.parse import quote

R = Path(__file__).resolve().parent.parent
C, S = R / "contenu", R / "src"
lire = lambda p: p.read_text(encoding="utf8")
J = lambda n: json.loads(lire(C / n))
SITE, AVIS, PHOTOS = J("site.json"), J("avis.json"), J("photos.json")
URL, TEL, TELI, MAIL = SITE["url"], SITE["tel"], SITE["tel_international"], SITE["mail"]
V = hashlib.md5((lire(S / "style.css") + lire(S / "site.js")).encode()).hexdigest()[:8]
NB, NOTE, CINQ = AVIS["nb"], AVIS["note"], AVIS["cinq"]
ACCROCHE = f"{NB} avis Google, {CINQ} fois 5 étoiles" if NB == CINQ else f"{NB} avis Google, note {NOTE}/5"
LIEN_AVIS = "https://search.google.com/local/reviews?placeid=" + SITE["place_id"]
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
e = lambda s: html.escape(str(s), quote=True)
wa = lambda m: f"https://wa.me/{TELI[1:]}?text={quote(m)}"
WA = wa("Bonjour, j'ai un problème de nuisibles. Voici une photo et ma commune : ")


def typo(s):
    """Apostrophes et espaces insécables à la française, hors balises."""
    def t(x):
        x = x.replace("'", "’").replace("&#x27;", "’")
        x = re.sub(r" ([?!;:»])", "\u00a0\\1", x).replace("« ", "«\u00a0")
        x = x.replace("€ TTC", "€\u00a0TTC")
        return re.sub(r"(\d) (€|%|°C|cm\b|mm\b|m²|km\b|heures?\b|jours?\b|mois\b|passages?\b|avis\b|fois\b)", "\\1\u00a0\\2", x)
    return "".join(x if x.startswith("<") else t(x) for x in re.split(r"(<[^>]*>)", s))


def date_fr(iso):
    a, m, j = iso.split("-")
    return f"{int(j)}{'er' if j == '01' else ''} {MOIS[int(m) - 1]} {a}"


# ---------- petits composants ----------
def ui(n):
    return f'<svg class="pic" aria-hidden="true"><use href="#u-{n}"/></svg>'


def picto(n, c=""):
    return f'<svg{f" class={chr(34)}{c}{chr(34)}" if c else ""} aria-hidden="true"><use href="/icones.svg?v={VI}#{n}"/></svg>'


SYMB = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
        '<symbol id="u-tel" viewBox="0 0 24 24"><path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.200-2.200c.3-.3.7-.4 1-.2 1.100.4 2.300.6 3.600.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.200.2 2.400.6 3.600.1.3 0 .7-.2 1z"/></symbol>'
        '<symbol id="u-photo" viewBox="0 0 24 24"><path d="M9 4 7.400 6H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-3.400L15 4zm3 13.500a4.500 4.500 0 1 1 0-9 4.500 4.500 0 0 1 0 9zm0-2a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z"/></symbol>'
        '<symbol id="u-devis" viewBox="0 0 24 24"><path d="M6 2h9l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm8 1.500V8h4.500zM8 11v2h8v-2zm0 4v2h8v-2z"/></symbol>'
        '<symbol id="u-etoile" viewBox="0 0 24 24"><path d="m12 2.500 2.900 6.200 6.800.8-5 4.700 1.300 6.700-6-3.300-6 3.300 1.300-6.700-5-4.700 6.800-.8z"/></symbol></svg>')
ETOILES = '<span class="etoiles" aria-hidden="true">' + '<svg><use href="#u-etoile"/></svg>' * 5 + "</span>"
B_TEL = f'<a class="bouton rouge" href="tel:{TELI}">{ui("tel")}Appeler {TEL}</a>'
B_WA = f'<a class="bouton wa" href="{WA}" rel="noopener">{ui("photo")}Envoyer une photo sur WhatsApp</a>'
B_DEVIS = '<a class="bouton trait" href="/contact/">Demander un devis</a>'
NOTE_AVIS = f'<p class="note">{ETOILES}<a href="{LIEN_AVIS}" rel="noopener">{ACCROCHE}</a></p>'


def img(n, sizes="(min-width:900px) 560px, 100vw", tot=False, alt=None):
    p = PHOTOS[n]
    f = lambda w: f"/images/photos/{n}-{w}.webp"
    d = p["t"][min(1, len(p["t"]) - 1)]
    return (f'<img src="{f(d)}" srcset="{", ".join(f"{f(w)} {w}w" for w in p["t"])}" sizes="{sizes}" '
            f'width="{p["w"]}" height="{p["h"]}" alt="{e(p["alt"] if alt is None else alt)}"'
            + (' fetchpriority="high">' if tot else ' loading="lazy" decoding="async">'))


def panneau(nom, fin=False, grand=True, trace=False):
    em = .61 * len(nom) + 1.6
    st = f' style="--t:min({min(3.1, 27 / em):.2f}rem,{min(12, 74 / em):.2f}vw)"' if grand else ""
    return f'<span class="panneau{" fin" if fin else ""}{" trace" if trace else ""}"{st}><span>{e(nom)}</span></span>'


def scene(nom, plaque, fin, pic=None, photo=None, legende=None):
    s = f'{panneau(nom, fin)}<span class="panonceau">{typo(e(plaque))}</span>'
    if photo:
        return (f'<figure class="scene photo"><div class="cadre">{img(photo, "(min-width:900px) 500px, 100vw", True)}'
                f'<div class="support" aria-hidden="true">{s}</div></div>'
                + (f"<figcaption>{typo(e(legende))}</figcaption>" if legende else "") + "</figure>")
    return f'<div class="scene" aria-hidden="true"><div class="support">{picto(pic, "perche") if pic else ""}{s}</div></div>'


def temoignages(cles):
    r = ""
    for k in cles:
        a = AVIS["temoignages"][k]
        r += f'<blockquote><p>« {e(a["texte"])} »</p><footer>Avis Google, {a["date"]}. {e(a["sujet"])}</footer></blockquote>'
    return f'<div class="avis">{typo(r)}</div>'


# ---------- textes : petit Markdown ----------
def ligne(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m[2]}"' + (' rel="noopener"' if m[2].startswith("http") else "") + f">{m[1]}</a>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def ancre(s):
    s = unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60].strip("-")


def blocs(t):
    """Convertit un bloc de Markdown simple en HTML."""
    out, L, i = [], t.strip("\n").split("\n"), 0
    while i < len(L):
        l = L[i].rstrip()
        if not l:
            i += 1
        elif l.startswith("### "):
            out.append(f"<h3>{ligne(l[4:])}</h3>"); i += 1
        elif l.startswith("## "):
            out.append(f'<h2 id="{ancre(l[3:])}">{ligne(l[3:])}</h2>'); i += 1
        elif re.match(r"(- |\d+\. )", l):
            o = l[0] != "-"; it = []
            while i < len(L) and re.match(r"\d+\. " if o else "- ", L[i]):
                it.append(f"<li>{ligne(re.sub(r'^(- |[0-9]+[.] )', '', L[i]))}</li>"); i += 1
            out.append(("<ol>" if o else "<ul>") + "".join(it) + ("</ol>" if o else "</ul>"))
        elif l.startswith("|"):
            rg = []
            while i < len(L) and L[i].startswith("|"):
                rg.append([ligne(c.strip()) for c in L[i].strip().strip("|").split("|")]); i += 1
            h = "".join(f'<th scope="col">{c}</th>' if c else "<td></td>" for c in rg[0])
            b = "".join("<tr>" + "".join(f'<th scope="row">{c}</th>' if k == 0 else f"<td>{c}</td>" for k, c in enumerate(r)) + "</tr>" for r in rg[1:])
            out.append(f'<div class="defile" tabindex="0" role="group" aria-label="Tableau"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>')
        elif l.startswith("> "):
            q = []
            while i < len(L) and L[i].startswith(">"):
                q.append(L[i][1:].strip()); i += 1
            out.append(f'<div class="retenir">{blocs(chr(10).join(q))}</div>')
        elif l.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", l)
            haut = ' class="haute"' if PHOTOS[m[2]]["h"] > PHOTOS[m[2]]["w"] else ""
            out.append(f'<figure{haut}>{img(m[2], "(min-width:900px) 700px, 100vw")}' + (f"<figcaption>{ligne(m[1])}</figcaption>" if m[1] else "") + "</figure>"); i += 1
        elif l.startswith("{{"):
            out.append(COURT[l.strip("{} ").split()[0]](*l.strip("{} ").split()[1:])); i += 1
        else:
            out.append(f"<p>{ligne(l)}</p>"); i += 1
    return "".join(out)


nu = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def corps(t):
    """Rend le texte d'une page. Renvoie (html, questions)."""
    h, faq = "", []
    for part in re.split(r"(?m)^(?=## )", t):
        if not part.strip():
            continue
        titre = part.split("\n", 1)[0][3:].strip() if part.startswith("## ") else ""
        reste = part.split("\n", 1)[1] if titre and "\n" in part else part
        if titre == "L'essentiel":
            r = [x[2:].split(" : ", 1) for x in reste.strip().split("\n") if x.startswith("- ")]
            h += '<div class="essentiel"><h2>L\'essentiel</h2><dl>' + "".join(f"<div><dt>{ligne(a)}</dt><dd>{ligne(b)}</dd></div>" for a, b in r) + "</dl></div>"
        elif titre == "À retenir":
            h += f'<div class="essentiel"><h2>À retenir</h2>{blocs(reste)}</div>'
        elif titre == "Questions fréquentes":
            q = [x.split("\n", 1) for x in re.split(r"(?m)^### ", reste) if x.strip()]
            h += '<h2 id="questions">Questions fréquentes</h2>'
            for a, b in q:
                b = blocs(b); faq.append((a.strip(), nu(b)))
                h += f"<details><summary>{ligne(a.strip())}</summary><div>{b}</div></details>"
        elif titre == "Sources":
            h += f'<h2>Sources</h2><div class="sources">{blocs(reste)}</div>'
        else:
            h += blocs(part)
    return typo(h), faq


def charger(d):
    r = {}
    for p in sorted((C / d).glob("*.md")):
        tete, txt = lire(p).split("\n---\n", 1)
        m = dict(x.split(":", 1) for x in tete.strip().split("\n") if ":" in x)
        m = {k.strip(): v.strip() for k, v in m.items()}
        m["texte"], m["cle"] = txt, p.stem
        m.setdefault("maj", SITE["maj"])
        r[p.stem] = m
    return r


# ---------- données ----------
N, K, PROS, ART, PG = (charger(x) for x in ("nuisibles", "communes", "pros", "articles", "pages"))
FAM = [(f, [N[k] for k in l]) for f, l in SITE["familles"]]
COM = [K[k] for k in SITE["communes"]]
SEC = [PROS[k] for k in SITE["secteurs"]]
ARTS = sorted(ART.values(), key=lambda a: a["date"], reverse=True)
for k in N.values():
    k["url"] = f'/{k["adresse"]}/'
for k in K.values():
    k["url"] = f'/zones-intervention/{k["cle"]}/'
for k in PROS.values():
    k["url"] = "/professionnels/" if k["cle"] == "index" else f'/professionnels/{k["cle"]}/'
for k in ART.values():
    k["url"] = f'/blog/{k["cle"]}/'
prix = lambda n: f'À partir de {n["prix"]} € TTC' if n.get("prix") else "Sur devis gratuit"
dans = lambda k: ("au " if k["prep"] == "au" else "à ") + (k["nom"][3:] if k["prep"] == "au" else k["nom"])

pictos = json.loads(lire(Path(__file__).parent / "site" / "pictos.json"))
sprite = '<svg xmlns="http://www.w3.org/2000/svg">' + "".join(f'<symbol id="{k}" viewBox="0 0 512 512">{b}</symbol>' for k, b in pictos.items()) + "</svg>"
(S / "icones.svg").write_text(sprite, encoding="utf8")
VI = hashlib.md5(sprite.encode()).hexdigest()[:6]

# ---------- données structurées ----------
ORG = {"@type": "LocalBusiness", "@id": URL + "/#entreprise", "name": "Clermont Nuisibles", "url": URL + "/", "telephone": TELI,
       "image": URL + "/images/og.jpg", "address": {"@type": "PostalAddress", "postalCode": "63000", "addressLocality": "Clermont-Ferrand", "addressRegion": "Puy-de-Dôme", "addressCountry": "FR"}}


def org_complet():
    return {**ORG, "email": MAIL, "logo": URL + "/images/logo.webp", "description": SITE["description"], "slogan": SITE["slogan"],
            "priceRange": "À partir de 80 €", "currenciesAccepted": "EUR", "hasMap": "https://www.google.com/maps/place/?q=place_id:" + SITE["place_id"],
            "founder": {"@type": "Person", "@id": URL + "/#evan", "name": "Evan Penaranda", "jobTitle": "Technicien en dératisation et désinsectisation", "url": URL + "/a-propos/", "image": URL + "/images/photos/evan-nid-800.webp"},
            "identifier": {"@type": "PropertyValue", "propertyID": "SIRET", "value": SITE["siret"]}, "knowsLanguage": "fr", "knowsAbout": [n["service"] for n in N.values()],
            "hasCredential": {"@type": "EducationalOccupationalCredential", "name": "Certibiocide", "recognizedBy": {"@type": "Organization", "name": "Ministère de la Transition écologique"}},
            "areaServed": [{"@type": "City", "name": k["nom"]} for k in COM] + [{"@type": "AdministrativeArea", "name": "Puy-de-Dôme"}],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}],
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Interventions anti-nuisibles", "itemListElement": [
                {"@type": "Offer", **({"priceSpecification": {"@type": "PriceSpecification", "minPrice": int(n["prix"]), "priceCurrency": "EUR", "valueAddedTaxIncluded": True}} if n.get("prix") else {}),
                 "itemOffered": {"@type": "Service", "name": n["service"], "url": URL + n["url"]}} for _, l in FAM for n in l]}}


ld_faq = lambda q: {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q]}


def ld_service(nom, url, zone, p=None, desc=""):
    d = {"@type": "Service", "name": nom, "serviceType": nom, "url": URL + url, "description": desc, "provider": ORG,
         "areaServed": [{"@type": "City", "name": z} if z != "Puy-de-Dôme" else {"@type": "AdministrativeArea", "name": z} for z in zone]}
    if p:
        d["offers"] = {"@type": "Offer", "priceSpecification": {"@type": "PriceSpecification", "minPrice": int(p), "priceCurrency": "EUR", "valueAddedTaxIncluded": True}}
    return d


# ---------- gabarit ----------
def nav():
    m = "".join(f"<div><b>{f}</b>" + "".join(f'<a href="{n["url"]}">{n["nom"]}</a>' for n in l) + "</div>" for f, l in FAM)
    p = "<div><b>Votre activité</b>" + "".join(f'<a href="{s["url"]}">{s["menu"]}</a>' for s in SEC) + '</div><div><b>Votre contrat</b><a href="/professionnels/">Comment ça marche</a><a href="/professionnels/#devis-pro">Demander un devis pro</a></div>'
    return (f'<nav class="menu" id="menu" aria-label="Menu principal"><ul>'
            f'<li><button type="button" aria-expanded="false" aria-controls="m-n">Nuisibles</button><div class="tiroir" id="m-n">{m}</div></li>'
            f'<li><button type="button" aria-expanded="false" aria-controls="m-p">Professionnels</button><div class="tiroir" id="m-p">{p}</div></li>'
            '<li><a href="/tarifs/">Tarifs</a></li><li><a href="/zones-intervention/">Communes</a></li><li><a href="/blog/">Conseils</a></li><li><a href="/a-propos/">Qui je suis</a></li><li><a href="/contact/">Contact</a></li></ul></nav>')


def pied():
    a = "".join(f'<li><a href="{N[k]["url"]}">{N[k]["service"]}</a></li>' for k in SITE["pied_nuisibles"])
    b = "".join(f'<li><a href="{k["url"]}">{k["nom"]}</a></li>' for k in COM[:9]) + '<li><a href="/zones-intervention/">Toutes les communes</a></li>'
    c = "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in (("Professionnels", "/professionnels/"), ("Tarifs", "/tarifs/"), ("Conseils et articles", "/blog/"), ("Qui je suis", "/a-propos/"), ("Contact et devis", "/contact/"), ("Mentions légales", "/mentions-legales/")))
    return typo(f'<footer class="pied"><div class="large"><div><a class="tel" href="tel:{TELI}">{TEL}</a><p>Clermont Nuisibles, dératisation et désinsectisation à Clermont-Ferrand et dans tout le Puy-de-Dôme. Je réponds 24h/24, 7j/7.</p>'
                f'<p><a href="mailto:{MAIL}">{MAIL}</a><br><a href="{LIEN_AVIS}" rel="noopener">{ACCROCHE}</a></p><ul>{c}</ul></div>'
                f"<div><h2>Nuisibles</h2><ul>{a}</ul></div><div><h2>Communes</h2><ul>{b}</ul></div>"
                f'<p class="bas">Clermont Nuisibles, entreprise individuelle Evan Penaranda. SIRET {SITE["siret"]}. Certifié Certibiocide.</p></div></footer>')


NAV, PIED = typo(nav()), pied()
BARRE = (f'<nav class="barre" aria-label="Contact rapide"><a href="tel:{TELI}">{ui("tel")}Appeler</a><a href="{WA}" rel="noopener">{ui("photo")}WhatsApp</a><a href="/contact/">{ui("devis")}Devis</a></nav>')
PAGES = []


def page(url, titre, desc, main, ld=(), fil=(), maj=None, robots=None, og="website"):
    fil = [("Accueil", "/")] + list(fil)
    main = re.sub(r"<h[12][^>]*>.*?</h[12]>", lambda m: re.sub(r"(Puy-de-Dôme|Clermont-Ferrand|Pont-du-Château|Cournon-d.Auvergne)", r'<span class="nb">\1</span>', m[0]), main, flags=re.S)
    g = list(ld)
    if len(fil) > 1:
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": URL + u} for i, (n, u) in enumerate(fil)]})
    data = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))}</script>' if g else ""
    can = "" if robots else f'<link rel="canonical" href="{URL}{url}">'
    h = f"""<!doctype html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots or 'index, follow, max-image-preview:large, max-snippet:-1'}">{can}
<meta name="theme-color" content="#B5121B">
<meta property="og:type" content="{og}"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="Clermont Nuisibles">
<meta property="og:title" content="{e(titre)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}{url}"><meta property="og:image" content="{URL}/images/og.jpg?v=2"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png" type="image/png" sizes="192x192"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preload" href="/fonts/overpass-titres.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/atkinson-texte.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={V}"><script src="/site.js?v={V}" defer></script>
{data}
</head><body>{SYMB}
<a class="evite" href="#contenu">Aller au contenu</a>
<header class="entete"><div class="large"><a class="marque" href="/"><img src="/images/logo-sm.webp" width="46" height="46" alt=""><span>Clermont Nuisibles</span></a>{NAV}<a class="bouton rouge" href="tel:{TELI}">{ui("tel")}{TEL}</a><button class="burger" type="button" aria-expanded="false" aria-controls="menu">Menu</button></div></header>
<main id="contenu">{main}</main>
{PIED}{BARRE}
</body></html>
"""
    p = S / url.strip("/") / "index.html" if not url.endswith(".html") else S / url.strip("/")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(h, encoding="utf8")
    if not robots:
        PAGES.append((url, maj or SITE["maj"]))


def fil_h(fil):
    return '<nav class="fil" aria-label="Fil d\'Ariane"><a href="/">Accueil</a>' + "".join(f' / <a href="{u}">{n}</a>' for n, u in fil[:-1]) + f" / {fil[-1][0]}</nav>"


# ---------- formulaires ----------
OPT = '<option value="" selected disabled>Choisissez</option>' + "".join(f'<optgroup label="{f}">' + "".join(f'<option>{n["nom"]}</option>' for n in l) + "</optgroup>" for f, l in FAM) + "<option>Autre, ou je ne sais pas</option>"
RETOUR = (f'<p class="message ok" tabindex="-1" role="status" hidden>Merci, votre demande est bien partie. Je vous recontacte rapidement.</p>'
          f'<p class="message ko" tabindex="-1" role="alert" hidden>Le message n\'a pas pu partir. Appelez-moi au <a href="tel:{TELI}">{TEL}</a> ou écrivez à <a href="mailto:{MAIL}">{MAIL}</a>.</p>')
RGPD = '<p>Vos informations servent uniquement à vous répondre. <a href="/mentions-legales/#donnees-personnelles">En savoir plus</a>.</p>'


def form(idf, sujet, champs, bouton):
    return typo(f'<div class="bloc-form" id="{idf}">{RETOUR}<form class="form" method="post" action="{SITE["formspree"]}" data-envoi>{champs}'
                f'<div class="piege" aria-hidden="true"><label>Ne pas remplir<input name="_gotcha" tabindex="-1" autocomplete="off"></label></div><input type="hidden" name="_subject" value="{sujet}">'
                f'<button class="bouton rouge" type="submit">{bouton}</button>{RGPD}</form></div>')


def champ(i, nom, label, plus="", type_="text", aide=""):
    return f'<div><label for="{i}">{label}{f" <small>({aide})</small>" if aide else ""}</label><input id="{i}" name="{nom}" type="{type_}" {plus}></div>'


F_RAPPEL = form("rappel", "Rappel demandé - clermont-nuisibles.fr",
                '<div class="deux">' + champ("r-nom", "nom", "Votre nom", 'required maxlength="80" autocomplete="name"') + champ("r-tel", "tel", "Votre téléphone", 'required maxlength="25" autocomplete="tel" inputmode="tel"', "tel") + "</div>"
                '<div class="deux">' + champ("r-com", "commune", "Votre commune", 'required maxlength="60" autocomplete="address-level2"') + f'<div><label for="r-nui">Le nuisible</label><select id="r-nui" name="nuisible" required>{OPT}</select></div></div>', "Être rappelé")
F_DEVIS = form("devis", "Demande de devis - clermont-nuisibles.fr",
               '<div class="deux">' + champ("nom", "nom", "Votre nom", 'required maxlength="80" autocomplete="name"') + champ("tel", "tel", "Votre téléphone", 'required maxlength="25" autocomplete="tel" inputmode="tel"', "tel") + "</div>"
               '<div class="deux">' + champ("email", "email", "Votre e-mail", 'maxlength="120" autocomplete="email"', "email", "facultatif") + champ("commune", "commune", "Votre commune", 'required maxlength="60" autocomplete="address-level2"') + "</div>"
               f'<div><label for="nuisible">Le nuisible</label><select id="nuisible" name="nuisible" required>{OPT}</select></div>'
               '<div><label for="msg">Ce que vous avez vu</label><textarea id="msg" name="message" rows="5" required maxlength="2000" placeholder="Où, depuis quand, dans quelles pièces"></textarea></div>', "Envoyer ma demande")


def f_pro(choix=""):
    o = '<option value="" disabled' + ("" if choix else " selected") + ">Choisissez</option>" + "".join(f'<option{" selected" if s["menu"] == choix else ""}>{s["menu"]}</option>' for s in SEC) + "<option>Commerce, bureau ou entrepôt</option><option>École, crèche ou établissement de santé</option><option>Autre</option>"
    return form("devis-pro", "DEMANDE PRO - clermont-nuisibles.fr",
                '<div class="deux">' + champ("p-etab", "etablissement", "Votre établissement", 'required maxlength="100" autocomplete="organization"') + f'<div><label for="p-sec">Votre activité</label><select id="p-sec" name="secteur" required>{o}</select></div></div>'
                '<fieldset><legend>Votre besoin</legend><div class="cases">' + "".join(f'<label><input type="checkbox" name="besoin[]" value="{x}">{x}</label>' for x in ("Un problème en cours", "Un contrat annuel", "Un contrôle sanitaire à préparer", "Un devis pour comparer")) + "</div></fieldset>"
                '<div class="deux">' + champ("p-com", "commune", "Commune du site", 'required maxlength="60" autocomplete="address-level2"') + champ("p-surf", "surface", "Surface ou nombre de lots", 'maxlength="60"', aide="environ") + "</div>"
                '<div class="deux">' + champ("p-nom", "nom", "Votre nom", 'required maxlength="80" autocomplete="name"') + champ("p-tel", "tel", "Votre téléphone", 'required maxlength="25" autocomplete="tel" inputmode="tel"', "tel") + "</div>"
                + champ("p-mail", "email", "Votre e-mail professionnel", 'required maxlength="120" autocomplete="email"', "email") +
                '<div><label for="p-msg">Précisions <small>(facultatif)</small></label><textarea id="p-msg" name="message" rows="4" maxlength="2000" placeholder="Nuisible constaté, horaires de passage possibles, date du prochain contrôle"></textarea></div>', "Demander mon devis pro")


ESTIM = typo('<div class="est" data-est><div><fieldset><legend>Quel nuisible ?</legend><div class="opts" data-k="n">'
             + "".join(f'<button type="button" data-p="{N[k].get("prix", "")}">{N[k]["court"]}</button>' for k in SITE["estimation"]) + '<button type="button" data-p="">Autre nuisible</button></div></fieldset>'
             '<fieldset><legend>Quel lieu ?</legend><div class="opts" data-k="l"><button type="button">Appartement</button><button type="button">Maison</button><button type="button">Commerce ou restaurant</button><button type="button">Immeuble</button></div></fieldset>'
             '<fieldset><legend>Pour quand ?</legend><div class="opts" data-k="u"><button type="button">Aujourd\'hui</button><button type="button">Cette semaine</button><button type="button">Je me renseigne</button></div></fieldset></div>'
             '<div class="est-r" aria-live="polite"><p class="px">Votre prix de départ</p><p>Répondez aux trois questions : il s\'affiche ici, avec un message WhatsApp déjà rédigé.</p></div></div>')
LISTE_N = '<div class="familles">' + "".join(f"<div><h3>{f}</h3><ul>" + "".join(f'<li><a href="{n["url"]}">{picto(n["picto"])}<span>{n["nom"]}</span>' + (f'<small>dès {n["prix"]} €</small>' if n.get("prix") else "") + "</a></li>" for n in l) + "</ul></div>" for f, l in FAM) + "</div>"
PLAQUES = '<ul class="plaques">' + "".join(f'<li><a href="{k["url"]}">{panneau(k["nom"], grand=False)}</a></li>' for k in COM) + "</ul>"
AVERTI = '<p>Avis laissés sur Google par des clients, recopiés sans leur nom. Seules les fautes de frappe sont corrigées, et les coupes sont signalées par […].</p>'
APPEL = lambda t, x: f'<section class="s volvic"><div class="large duo"><div><h2>{typo(t)}</h2><p class="chapo">{typo(x)}</p><div class="actions">{B_TEL}</div></div>{F_RAPPEL}</div></section>'
COURT = {
    "avis": lambda *k: temoignages(k),
    "barres": lambda *_: '<ul class="barres">' + "".join(f'<li>{a}<i style="--v:{b}">{b} %</i></li>' for a, b in SITE["barometre"]) + "</ul>",
    "tarifs": lambda *_: '<div class="defile prix"><table><thead><tr><th scope="col">Nuisible</th><th scope="col">Prix de départ</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="{n["url"]}">{n["nom"]}</a></td><td>{prix(n)}</td></tr>' for _, l in FAM for n in l) + '<tr><td><a href="/professionnels/">Contrats professionnels</a></td><td>Sur devis gratuit</td></tr></tbody></table></div>',
    "nuisibles": lambda *_: LISTE_N,
    "contact": lambda *_: f'<div class="actions">{B_TEL}{B_WA}</div>',
}


def liens(l, t):
    return f'<h2>{t}</h2><ul class="liens">' + "".join(f'<li><a href="{x["url"]}">{picto(x["picto"]) if x.get("picto") else ""}{e(x.get("nom") or x.get("menu") or x["h1"])}</a></li>' for x in l) + "</ul>"


# ---------- pages ----------
def fiche(titre, p, garantie=False):
    return (f'<aside class="cote"><div class="fiche"><p>{titre}</p><p class="px">{p}</p>{B_TEL}{B_WA}<a class="bouton blanc" href="/contact/">Demander un devis</a>'
            '<ul><li>Déplacement et devis gratuits</li><li>Intervention dans la journée</li><li>Joignable 24h/24, 7j/7</li>' + ("<li>Garantie 6 mois</li>" if garantie else "") + f'<li>Certifié Certibiocide</li><li><a href="{LIEN_AVIS}" rel="noopener">{ACCROCHE}</a></li></ul></div></aside>')


def p_nuisible(n):
    h, faq = corps(n["texte"])
    fil = [("Nuisibles", "/#nuisibles"), (n["nom"], n["url"])]
    plaque = prix(n)
    vois = [N[k] for k in n["voisins"].split()]
    m = (f'<section class="tete"><div class="large"><div>{fil_h(fil)}<h1>{typo(e(n["h1"]))}</h1><p class="chapo">{typo(ligne(n["chapo"]))}</p><div class="actions">{B_TEL}{B_WA}</div>{NOTE_AVIS}</div>'
         + scene(n["panneau"], plaque, True, n["picto"], n.get("photo"), n.get("legende")) + "</div></section>"
         f'<div class="corps"><div class="large"><article class="texte">{h}{liens(vois, "Autres nuisibles fréquents")}</article>{typo(fiche(n["service"], f'Dès {n["prix"]} € TTC' if n.get("prix") else "Sur devis gratuit", n.get("garantie") == "oui"))}</div></div>'
         + APPEL(n.get("appel", "Un doute ? Je vous rappelle"), "Laissez votre numéro. Je vous dis si je peux intervenir, quand, et à partir de quel prix."))
    ld = [ld_service(n["service"] + " à Clermont-Ferrand", n["url"], ["Clermont-Ferrand", "Puy-de-Dôme"], n.get("prix"), n["description"])]
    page(n["url"], n["titre"], n["description"], m, ld + ([ld_faq(faq)] if faq else []), fil, n["maj"])


def p_commune(k):
    h, faq = corps(k["texte"])
    fil = [("Communes", "/zones-intervention/"), (k["nom"], k["url"])]
    vois = [K[x] for x in k["voisins"].split()]
    tab = '<div class="defile prix"><table><thead><tr><th scope="col">Nuisible</th><th scope="col">Prix de départ</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="{N[x]["url"]}">{N[x]["service"]}</a></td><td>{prix(N[x])}</td></tr>' for x in k["nuisibles"].split()) + "</tbody></table></div>"
    d = dans(k)
    m = (f'<section class="tete"><div class="large"><div>{fil_h(fil)}<h1>{typo(e(k["h1"]))}</h1><p class="chapo">{typo(ligne(k["chapo"]))}</p><div class="actions">{B_TEL}{B_WA}</div>{NOTE_AVIS}</div>'
         + scene(k["nom"], "Déplacement gratuit", False) + "</div></section>"
         f'<div class="corps"><div class="large"><article class="texte">{h}'
         + typo(f"<h2>Tarifs {d}</h2><p>Le déplacement et le devis sont gratuits. Le prix exact vous est donné avant l'intervention. Rats, souris et cafards sont garantis 6 mois.</p>{tab}{liens(vois, 'Communes voisines')}")
         + f'</article>{typo(fiche(f"Intervention {d}", "Dès 80 € TTC", False))}</div></div>'
         + APPEL(f"Un nuisible {d} ?", "Laissez votre numéro, ou appelez-moi directement. C'est moi qui réponds et moi qui me déplace."))
    ld = [ld_service(f"Dératisation et désinsectisation {d}", k["url"], [k["nom"]], 80, k["description"])]
    page(k["url"], k["titre"], k["description"], m, ld + ([ld_faq(faq)] if faq else []), fil, k["maj"])


def p_pro(s):
    h, faq = corps(s["texte"])
    fil = [("Professionnels", "/professionnels/")] + ([] if s["cle"] == "index" else [(s["menu"], s["url"])])
    autres = [x for x in SEC if x is not s]
    m = (f'<section class="tete"><div class="large"><div>{fil_h(fil)}<h1>{typo(e(s["h1"]))}</h1><p class="chapo">{typo(ligne(s["chapo"]))}</p><div class="actions"><a class="bouton rouge" href="#devis-pro">Demander un devis pro</a><a class="bouton trait" href="tel:{TELI}">{ui("tel")}{TEL}</a></div>{NOTE_AVIS}</div>'
         + scene(s["panneau"], s["plaque"], False) + "</div></section>"
         f'<div class="corps"><div class="large"><article class="texte">{h}{liens(autres, "Votre activité")}</article>'
         + typo(f'<aside class="cote"><div class="fiche"><p>Contrat ou intervention ponctuelle</p><p class="px">Sur devis gratuit</p><a class="bouton rouge" href="#devis-pro">Demander un devis pro</a><a class="bouton blanc" href="tel:{TELI}">{ui("tel")}{TEL}</a><ul><li>Rapport écrit à chaque passage</li><li>Passage hors ouverture possible</li><li>Un seul interlocuteur</li><li>Certifié Certibiocide</li><li>Facture avec TVA</li></ul></div></aside>')
         + f'</div></div><section class="s volvic"><div class="large duo"><div><h2>Votre devis pro</h2><p class="chapo">{typo("Décrivez le site en deux minutes. Je vous rappelle pour préciser le besoin, puis je vous envoie un devis écrit, gratuit et sans engagement.")}</p></div>{f_pro("" if s["cle"] == "index" else s["menu"])}</div></section>')
    ld = [ld_service(s["service"], s["url"], ["Clermont-Ferrand", "Puy-de-Dôme"], None, s["description"])]
    page(s["url"], s["titre"], s["description"], m, ld + ([ld_faq(faq)] if faq else []), fil, s["maj"])


def p_article(a):
    h, faq = corps(a["texte"])
    fil = [("Conseils", "/blog/"), (a["court"], a["url"])]
    lies = [N[k] for k in a["nuisibles"].split()]
    haut = ' class="haute"' if a.get("photo") and PHOTOS[a["photo"]]["h"] > PHOTOS[a["photo"]]["w"] else ""
    ph = f'<figure{haut}>{img(a["photo"], "(min-width:900px) 700px, 100vw", True)}<figcaption>{typo(e(a.get("legende", "")))}</figcaption></figure>' if a.get("photo") else ""
    sig = typo(f'<div class="signature">{img("evan-nid", "72px")}<p>Écrit par <a href="/a-propos/">Evan Penaranda</a>, technicien certifié Certibiocide, fondateur de Clermont Nuisibles.</p></div>')
    m = (f'<section class="tete"><div class="large" style="grid-template-columns:1fr"><div>{fil_h(fil)}<h1 style="max-width:20ch">{typo(e(a["h1"]))}</h1><p class="chapo">{typo(ligne(a["chapo"]))}</p><p>Mis à jour le {date_fr(a["maj"])}</p></div></div></section>'
         f'<div class="corps"><div class="large"><article class="texte">{ph}{h}{sig}{liens(lies, "Pour aller plus loin") if lies else ""}</article>{typo(fiche("Besoin d&#x27;une intervention ?", "Dès 80 € TTC"))}</div></div>'
         + APPEL("Une question sur votre cas ?", "Décrivez-moi ce que vous voyez, je vous réponds avec un conseil clair et un prix de départ."))
    ld = [{"@type": "Article", "headline": a["h1"], "description": a["description"], "datePublished": a["date"], "dateModified": a["maj"], "inLanguage": "fr", "mainEntityOfPage": URL + a["url"],
           "image": URL + (f'/images/photos/{a["photo"]}-800.webp' if a.get("photo") else "/images/og.jpg"),
           "author": {"@type": "Person", "@id": URL + "/#evan", "name": "Evan Penaranda", "url": URL + "/a-propos/"}, "publisher": {"@type": "Organization", "name": "Clermont Nuisibles", "logo": {"@type": "ImageObject", "url": URL + "/images/logo.webp"}}}]
    page(a["url"], a["titre"], a["description"], m, ld + ([ld_faq(faq)] if faq else []), fil, a["maj"], og="article")


def p_simple(p, plus="", avant="", ld=()):
    h, faq = corps(p["texte"])
    fil = [(p["court"], p["url"])]
    m = (f'<section class="tete"><div class="large" style="grid-template-columns:1fr"><div>{fil_h(fil)}<h1>{typo(e(p["h1"]))}</h1><p class="chapo">{typo(ligne(p["chapo"]))}</p></div></div></section>{avant}'
         + (f'<div class="corps"><div class="large"><article class="texte">{h}</article>{typo(fiche("Une question ?", "Dès 80 € TTC")) if p.get("fiche") else ""}</div></div>' if h else "") + plus)
    page(p["url"], p["titre"], p["description"], m, list(ld) + ([ld_faq(faq)] if faq else []), fil, p["maj"])


def accueil():
    a = PG["accueil"]
    h, faq = corps(a["texte"])
    choix = "".join(f'<li><a href="{N[k]["url"]}" data-n="{N[k]["court"]}" data-p="{prix(N[k])}">{picto(N[k]["picto"])}<span>{N[k]["court"]}<br><small>{"dès " + N[k]["prix"] + " €" if N[k].get("prix") else "sur devis"}</small></span></a></li>' for k in SITE["choix"]) + f'<li><a href="#nuisibles" data-n="Autre" data-p="Sur devis gratuit">{picto("araignee")}<span>Autre<br><small>sur devis</small></span></a></li>'
    m = f"""<section class="heros"><div class="large"><div class="mots"><h1>{a["h1"]}</h1><p class="chapo">Rats, souris, punaises de lit, cafards, nids de guêpes ou de frelons : j'interviens dans la journée, partout dans le Puy-de-Dôme. Vous connaissez le prix avant que je commence.</p><div class="actions">{B_TEL}{B_WA}</div>{NOTE_AVIS}</div>
<figure>{img("evan-toit", "(min-width:900px) 540px, 100vw", True)}<div class="support" aria-hidden="true">{panneau("Nuisibles", True, trace=True)}<span class="panonceau">Intervention dans la journée</span></div></figure></div></section>
<section class="choix" aria-labelledby="t-choix"><div class="large"><h2 id="t-choix">Quel est votre problème ?</h2><ul>{choix}</ul></div></section>
<section class="s gris" id="estimation"><div class="large"><h2>Combien ça coûte chez vous ?</h2><p class="chapo">Trois questions, un prix de départ. Sans laisser vos coordonnées.</p>{ESTIM}</div></section>
<section class="s" id="nuisibles"><div class="large"><h2>Tous les nuisibles que je traite</h2><p class="chapo">Chaque page explique comment reconnaître le problème, ce que je fais et ce que vous pouvez faire tout de suite.</p>{LISTE_N}</div></section>
<section class="s gris"><div class="large duo"><div><h2>Comment ça se passe</h2><ol class="etapes"><li><b>Vous m'appelez ou m'envoyez une photo</b>Je vous dis ce que c'est, quand je peux venir et à partir de quel prix.</li><li><b>Je cherche la cause sur place</b>Par où ils entrent, où ils se cachent, ce qui les attire. Je vous annonce le prix exact.</li><li><b>Je traite</b>Avec des produits professionnels et des postes fermés, adaptés aux enfants et aux animaux de la maison.</li><li><b>Je vérifie et je vous laisse un rapport</b>Un second passage est prévu quand il est utile. Rats, souris et cafards sont garantis 6 mois.</li></ol></div><figure>{img("traitement-lit")}<figcaption>Traitement d'un sommier contre les punaises de lit.</figcaption></figure></div></section>
<section class="s volvic" id="professionnels"><div class="large"><h2>Restaurants, hôtels, syndics, mairies</h2><p class="chapo">Contrat annuel ou intervention ponctuelle, avec un rapport écrit à chaque passage pour vos contrôles et vos dossiers.</p><ul class="secteurs">{"".join(f'<li><a href="{s["url"]}">{s["menu"]}</a><p>{s["resume"]}</p></li>' for s in SEC)}</ul><div class="actions"><a class="bouton blanc" href="/professionnels/#devis-pro">Demander un devis pro</a></div></div></section>
<section class="s" id="avis"><div class="large"><h2>{ACCROCHE}</h2>{temoignages(a["avis"].split())}{AVERTI}<div class="actions"><a class="bouton trait" href="{LIEN_AVIS}" rel="noopener">Lire tous les avis sur Google</a></div></div></section>
<section class="s gris"><div class="large duo court"><figure>{img("evan-nid", "(min-width:900px) 440px, 100vw")}</figure><div><h2>C'est moi qui viens chez vous</h2><p class="chapo">Je m'appelle Evan Penaranda. J'ai créé Clermont Nuisibles à Clermont-Ferrand, et je travaille seul.</p><p>La personne que vous avez au téléphone est celle qui fait le diagnostic, qui traite et qui revient vérifier. Pas de centre d'appels, pas de sous-traitance.</p><p>Je suis certifié Certibiocide, le certificat obligatoire pour utiliser les produits professionnels contre les rongeurs et les insectes. Si votre problème n'a pas besoin d'intervention, je vous le dis.</p><p><a href="/a-propos/">En savoir plus sur moi</a></p></div></div></section>
<section class="s"><div class="large duo"><div><h2>Ce qui infeste le Puy-de-Dôme en 2026</h2><p class="chapo">Voici la part de chaque nuisible dans mes passages de l'année, d'après mon registre.</p><p>En été, ce sont les nids de guêpes. De juin à octobre, les punaises de lit. En novembre et en décembre, plus d'un passage sur deux concerne les rongeurs.</p><p><a href="/blog/barometre-nuisibles-puy-de-dome-2026/">Lire le baromètre complet, mois par mois</a></p></div>{COURT["barres"]()}</div></section>
<section class="s" id="communes"><div class="large"><h2>Partout dans le Puy-de-Dôme</h2><p class="chapo">Le déplacement est gratuit dans tout le département, en ville comme à la campagne.</p>{PLAQUES}</div></section>
<section class="s gris"><div class="large faq">{h}</div></section>"""
    m = typo(m) + APPEL("Laissez votre numéro, je vous rappelle", "Vous êtes au travail ou vous ne pouvez pas parler ? Indiquez votre commune et le nuisible, je m'occupe du reste.")
    page("/", a["titre"], a["description"], m, [org_complet(), {"@type": "WebSite", "@id": URL + "/#site", "url": URL + "/", "name": "Clermont Nuisibles", "inLanguage": "fr", "publisher": {"@id": URL + "/#entreprise"}}, ld_faq(faq)], maj=a["maj"])


accueil()
for x in N.values(): p_nuisible(x)
for x in COM: p_commune(x)
for x in PROS.values(): p_pro(x)
for x in ART.values(): p_article(x)
for k, x in PG.items():
    if k == "accueil": continue
    x["url"] = "/" + x["adresse"] + "/"
    if k == "contact":
        cote = typo(f'<div><h2>Le plus rapide</h2><div class="actions">{B_TEL}{B_WA}</div><p>Je réponds 24h/24, 7j/7. Une photo des traces ou de l\'insecte m\'aide à vous donner un prix tout de suite.</p><h2 style="margin-top:1.4em">Par e-mail</h2><p><a href="mailto:{MAIL}">{MAIL}</a></p><h2 style="margin-top:1.4em">Vous êtes professionnel ?</h2><p>Restaurant, hôtel, syndic, mairie : le <a href="/professionnels/#devis-pro">formulaire professionnel</a> me donne tout ce qu\'il faut pour chiffrer.</p><h2 style="margin-top:1.4em">Où je me déplace</h2><p>Uniquement chez vous, à Clermont-Ferrand et dans tout le Puy-de-Dôme. Je ne reçois pas de public.</p></div>')
        p_simple(x, avant=f'<section class="s gris"><div class="large duo" style="align-items:start"><div><h2>Votre demande de devis</h2>{F_DEVIS}</div>{cote}</div></section>', ld=[{"@type": "ContactPage", "url": URL + x["url"], "mainEntity": org_complet()}])
    elif k == "zones":
        p_simple(x, avant=f'<section class="s" style="padding:0 0 30px"><div class="large">{PLAQUES}</div></section>', ld=[ld_service("Dératisation et désinsectisation dans le Puy-de-Dôme", x["url"], [c["nom"] for c in COM] + ["Puy-de-Dôme"], 80, x["description"])], plus=APPEL("Votre commune n'est pas dans la liste ?", "Donnez-moi son nom : je me déplace gratuitement dans tout le Puy-de-Dôme."))
    elif k == "blog":
        l = "".join(f'<li><a href="{a["url"]}">{a["h1"]}</a><p>{a["chapo"]}</p></li>' for a in ARTS)
        p_simple(x, plus=typo(f'<section class="s" style="padding-top:0"><div class="large"><ul class="articles">{l}</ul></div></section>') + APPEL("Votre question n'est pas dans la liste ?", "Appelez-moi ou laissez votre numéro : je vous réponds directement."), ld=[{"@type": "Blog", "url": URL + x["url"], "name": x["h1"], "blogPost": [{"@type": "BlogPosting", "headline": a["h1"], "url": URL + a["url"], "datePublished": a["date"], "dateModified": a["maj"]} for a in ARTS]}])
    elif k == "tarifs":
        p_simple(x, avant=f'<section class="s gris"><div class="large"><h2>Votre estimation</h2>{ESTIM}</div></section>', plus=APPEL("Un prix précis pour votre cas ?", "Appelez-moi ou laissez votre numéro. Le devis est gratuit et sans engagement."))
    elif k == "a-propos":
        p_simple(x, ld=[{"@type": "AboutPage", "url": URL + x["url"], "mainEntity": org_complet()}], plus=APPEL("Parlons de votre problème", "Un appel suffit pour savoir si je peux intervenir, quand et à partir de quel prix."))
    else:
        p_simple(x)

page("/404.html", "Page introuvable | Clermont Nuisibles", "Cette page n'existe pas ou a changé d'adresse.",
     f'<section class="s"><div class="large"><h1>Cette page n\'existe pas</h1><p class="chapo" style="margin-top:1em">Elle a peut-être changé d\'adresse. Choisissez votre nuisible, ou appelez-moi.</p><div class="actions">{B_TEL}{B_WA}</div><h2 style="margin-top:1.4em">Tous les nuisibles</h2>{typo(LISTE_N)}</div></section>', robots="noindex")

# anciennes adresses : redirection simple, sans noindex pour transmettre la page de destination
for a, b in SITE["redirections"].items():
    p = S / a
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Clermont Nuisibles</title><link rel="canonical" href="{URL}{b}"><meta http-equiv="refresh" content="0;url={b}"></head><body><p>Cette page a changé d\'adresse : <a href="{b}">ouvrir la nouvelle page</a>.</p></body></html>\n', encoding="utf8")

(S / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{URL}{u}</loc><lastmod>{m}</lastmod></url>\n" for u, m in sorted(PAGES)) + "</urlset>\n", encoding="utf8")

L = [f"# Clermont Nuisibles\n\n> {SITE['description']}\n\n## Informations clés\n"]
L += [f"- Responsable et technicien : Evan Penaranda, certifié Certibiocide, intervient lui-même, sans sous-traitance\n- Téléphone : {TEL}, joignable 24h/24, 7j/7\n- E-mail : {MAIL}\n- Zone : Clermont-Ferrand et tout le Puy-de-Dôme (63), déplacement gratuit\n- Délai : intervention dans la journée\n- Avis : {ACCROCHE}\n- Garantie : 6 mois sur les rats, souris et cafards ; autres nuisibles selon le devis\n- Prix de départ TTC : nid de guêpes ou de frelons 80 €, rats ou souris 90 €, cafards ou punaises de lit 120 €, autres nuisibles sur devis gratuit\n- SIRET : {SITE['siret']}\n"]
L += ["\n## Nuisibles traités\n"] + [f"- [{n['service']} à Clermont-Ferrand]({URL}{n['url']}) : {n['description']}\n" for _, l in FAM for n in l]
L += ["\n## Professionnels\n"] + [f"- [{s['service']}]({URL}{s['url']}) : {s['description']}\n" for s in PROS.values()]
L += ["\n## Conseils et données\n"] + [f"- [{a['h1']}]({URL}{a['url']}) : {a['description']}\n" for a in ARTS]
L += ["\n## Communes\n"] + [f"- [{k['nom']}]({URL}{k['url']})\n" for k in COM]
L += ["\n## Autres pages\n"] + [f"- [{PG[k]['h1']}]({URL}{PG[k]['url']})\n" for k in ("tarifs", "zones", "a-propos", "contact")]
(S / "llms.txt").write_text("".join(L), encoding="utf8")
print(len(PAGES), "pages,", ACCROCHE)
