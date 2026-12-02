"""Découpage des documents en chunks de taille fixe, avec chevauchement."""

import re
from collections.abc import Iterator

from docflow.modeles import Chunk, Document

MOT = re.compile(r"\S+")


def decouper(doc: Document, taille: int = 200, chevauchement: int = 40) -> Iterator[Chunk]:
    """Découpe le texte en fenêtres de `taille` mots, qui se recouvrent de `chevauchement` mots."""
    if taille <= 0:
        raise ValueError("La taille doit être strictement positive.")
    if not 0 <= chevauchement < taille:
        raise ValueError("Le chevauchement doit être compris entre 0 et la taille (exclue).")

    mots = [m.span() for m in MOT.finditer(doc.texte)]
    if not mots:
        return

    pas = taille - chevauchement
    position = 0
    for depart in range(0, len(mots), pas):
        fenetre = mots[depart : depart + taille]
        debut = fenetre[0][0]
        fin = fenetre[-1][1]
        yield Chunk(
            source=doc.source,
            doc_empreinte=doc.empreinte,
            position=position,
            texte=doc.texte[debut:fin],
            debut=debut,
            fin=fin,
        )
        position += 1
        if depart + taille >= len(mots):
            break