"""docflow : préparation de documents pour un système RAG."""

import sys
from pathlib import Path

from docflow.lecture import charger_documents


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage : docflow <dossier>")
        sys.exit(1)

    dossier = Path(sys.argv[1])
    if not dossier.is_dir():
        print(f"Erreur : {dossier} n'est pas un dossier.")
        sys.exit(1)

    nombre = 0
    empreintes_vues: set[str] = set()
    doublons = 0

    for doc in charger_documents(dossier):
        nombre += 1
        marque = ""
        if doc.empreinte in empreintes_vues:
            doublons += 1
            marque = "  [DOUBLON]"
        empreintes_vues.add(doc.empreinte)
        print(
            f"{doc.source:<28} {doc.format:<5} {doc.nb_mots:>4} mots  "
            f"{doc.empreinte[:12]}{marque}"
        )

    print(f"\n{nombre} document(s), dont {doublons} doublon(s).")