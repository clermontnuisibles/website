#!/usr/bin/env python3
"""Met à jour les avis Google affichés sur tout le site.
Usage : python3 scripts/maj_avis.py NB_AVIS NOTE NB_5_ETOILES   (ex. 81 5,0 81)"""
import re, sys
from pathlib import Path

nb, note, cinq = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
if not (50 <= nb <= 5000 and 0 <= cinq <= nb and re.fullmatch(r"[1-5],\d", note)):
    sys.exit("Valeurs incohérentes, rien n'est modifié.")
SRC = Path(__file__).resolve().parent.parent / "src"
tout = cinq == nb
accroche = f"{nb} avis Google, {cinq} fois 5 étoiles" if tout else f"{nb} avis Google, note {note}/5"
carte = (f"<b>{cinq} fois 5 étoiles</b><small>sur {nb} avis Google</small>" if tout
         else f"<b>{note}/5 sur Google</b><small>sur {nb} avis Google</small>")
ACC = r"\d+ avis Google, (?:\d+ fois 5 étoiles|note \d,\d/5)"
ACCUEIL = [
    (r"<b>[^<]*</b><small>sur \d+ avis Google</small>", carte),
    (r"<b>\d,\d ★</b><span>sur Google, \d+ avis clients", f"<b>{note} ★</b><span>sur Google, {nb} avis clients"),
    (r"\d,\d sur 5 sur Google", f"{note} sur 5 sur Google"),
    (r"Plus de \d+ clients m'ont", f"Plus de {(nb - 1) // 10 * 10} clients m'ont"),
    (r"Voir les \d+ avis Google", f"Voir les {nb} avis Google"),
]
sorties = {}
for p in [*SRC.rglob("index.html"), SRC / "404.html", SRC / "llms.txt"]:
    if "admin" in p.parts:
        continue
    avant = s = p.read_text(encoding="utf8")
    s = re.sub(ACC, accroche, s)
    if p == SRC / "index.html":
        for motif, texte in ACCUEIL:
            s, n = re.subn(motif, texte, s)
            if n != 1:
                sys.exit(f"Texte attendu une fois, trouvé {n} : {motif}. Rien n'est modifié.")
    if s != avant:
        sorties[p] = s
for p, s in sorties.items():
    p.write_text(s, encoding="utf8")
print(len(sorties), "fichiers mis à jour :", accroche)
