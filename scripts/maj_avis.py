#!/usr/bin/env python3
"""Met à jour les avis Google affichés sur tout le site, puis refabrique les pages.
Usage : python3 scripts/maj_avis.py NB_AVIS NOTE NB_5_ETOILES   (ex. 81 5,0 81)"""
import json, re, runpy, sys
from pathlib import Path

nb, note, cinq = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
if not (50 <= nb <= 5000 and 0 <= cinq <= nb and re.fullmatch(r"[1-5],\d", note)):
    sys.exit("Valeurs incohérentes, rien n'est modifié.")
ICI = Path(__file__).resolve().parent
F = ICI.parent / "contenu" / "avis.json"
d = json.loads(F.read_text(encoding="utf8"))
d.update(nb=nb, note=note, cinq=cinq)
F.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
runpy.run_path(str(ICI / "build.py"), run_name="__main__")
print("À envoyer ensemble sur main : contenu/avis.json et le dossier src (git add -A).")
