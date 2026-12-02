"""Découvertue et lecture des fichiers texte d'un dossier."""

from collections.abc import Iterator
from pathlib import Path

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