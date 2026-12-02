"""docflow : préparation de documents pour un système RAG."""

import sys
from pathlib import Path

from docflow.lecture import charger_documents
from docflow.nettoyage import nettoyer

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
        doc = nettoyer(doc)
        nombre += 1
        marque = ""
        if doc.empreinte in empreintes_vues:
            doublons += 1
            marque = "  [DOUBLON]"
        empreintes_vues.add(doc.empreinte)
        apercu = doc.texte[:60].replace("\n", " | ")
        print(f"{doc.source:<26} {doc.nb_mots:>3} mots{marque}")
        print(f"    {apercu!r}")