#!/usr/bin/env python3
"""Met à jour la note et le nombre d'avis Google affichés sur l'accueil.
Usage : python3 scripts/maj_avis.py 81 5,0"""
import re, sys
from pathlib import Path

nb, note = int(sys.argv[1]), sys.argv[2]
if not (50 <= nb <= 5000 and re.fullmatch(r"[1-5],\d", note)):
    sys.exit("Valeurs incohérentes, rien n'est modifié.")
p = Path(__file__).resolve().parent.parent / "src" / "index.html"
s = p.read_text(encoding="utf8")
regles = [
    (r"<b>\d,\d/5</b> sur Google · \d+ avis", f"<b>{note}/5</b> sur Google · {nb} avis"),
    (r"<b>\d,\d ★</b><span>sur Google, \d+ avis clients", f"<b>{note} ★</b><span>sur Google, {nb} avis clients"),
    (r"\d,\d sur 5 sur Google", f"{note} sur 5 sur Google"),
    (r"Plus de \d+ clients m'ont", f"Plus de {(nb - 1) // 10 * 10} clients m'ont"),
    (r"Voir les \d+ avis Google", f"Voir les {nb} avis Google"),
]
for motif, texte in regles:
    s, n = re.subn(motif, texte, s)
    if n != 1:
        sys.exit(f"Texte attendu une fois, trouvé {n} : {motif}. Rien n'est modifié.")
p.write_text(s, encoding="utf8")
print("Accueil à jour :", nb, "avis,", note)
