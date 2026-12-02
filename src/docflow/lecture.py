"""Découvertue et lecture des fichiers texte d'un dossier."""

from collections.abc import Iterator
from pathlib import Path
from docflow.modeles import Document, calculer_empreinte

EXETENSIONS_SUPPORTEES = {".txt", ".md", ".html", ".htm"}

def trouver_fichiers(dossier: Path) -> Iterator[Path]:
    """Renvoie, un par un, les fichiers supportés du dossier et des sous-dossiers."""
    for chemin in sorted(dossier.rglob("*")):
        if not chemin.is_file():
            continue
        if chemin.suffix.lower() not in EXETENSIONS_SUPPORTEES:
            continue
        if any(partie.startswith(".") for partie in chemin.relative_to(dossier).parts):
            continue
        yield chemin 

def lire_texte(chemin: Path) -> str:
    """Lit un fichier texte en UTF-8, avec repli sur l'encodage Windows."""
    donnees = chemin.read_bytes()
    try:
        return donnees.decode("utf-8-sig")
    except UnicodeDecodeError:
        return donnees.decode("cp1252", errors="replace")

def charger_document(chemin: Path, racine: Path) -> Document:
    """Lit un fichier et construit le Document correspondant."""
    texte = lire_texte(chemin)
    return Document(
        source=chemin.relative_to(racine).as_posix(),
        texte=texte,
        format=chemin.suffix.lower().lstrip("."),
        taille_octets=chemin.stat().st_size,
        empreinte=calculer_empreinte(texte),
    )


def charger_documents(dossier: Path) -> Iterator[Document]:
    """Renvoie, un par un, les Documents de tous les fichiers supportés du dossier."""
    for chemin in trouver_fichiers(dossier):
        yield charger_document(chemin, dossier)