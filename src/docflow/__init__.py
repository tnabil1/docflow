"""docflow : préparation de documents pour un système RAG."""

import sys
from pathlib import Path

from docflow.decoupage import decouper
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
    doublons = 0
    total_chunks = 0
    empreintes_vues: set[str] = set()

    for doc in charger_documents(dossier):
        doc = nettoyer(doc)
        nombre += 1

        if doc.empreinte in empreintes_vues:
            doublons += 1
            print(f"{doc.source:<26} doublon ignoré")
            continue
        empreintes_vues.add(doc.empreinte)

        chunks = list(decouper(doc, taille=40, chevauchement=10))
        total_chunks += len(chunks)
        print(f"{doc.source:<26} {doc.nb_mots:>4} mots  {len(chunks)} chunk(s)")

        if len(chunks) > 1:
            for c in chunks:
                print(f"    [{c.identifiant}] {c.nb_mots:>2} mots, car. {c.debut}-{c.fin} : {c.texte[:40]!r}...")

    print(f"\n{nombre} document(s), {doublons} doublon(s) ignoré(s), {total_chunks} chunk(s).")