"""docflow : préparation de documents pour un système RAG."""

import sys
from pathlib import Path

from docflow.lecture import lire_texte, trouver_fichiers


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage : docflow <dossier>")
        sys.exit(1)

    dossier = Path(sys.argv[1])
    if not dossier.is_dir():
        print(f"Erreur : {dossier} n'est pas un dossier.")
        sys.exit(1)

    nombre = 0
    for chemin in trouver_fichiers(dossier):
        texte = lire_texte(chemin)
        nombre += 1
        apercu = texte[:50].replace("\n", " ")
        print(f"{chemin.relative_to(dossier)}  ({len(texte)} caractères)  {apercu!r}")

    print(f"\n{nombre} fichier(s) lu(s).")