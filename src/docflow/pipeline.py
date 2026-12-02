"""Orchestration du pipeline : lecture, nettoyage, déduplication, découpage."""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from docflow.decoupage import decouper
from docflow.lecture import charger_documents
from docflow.modeles import Chunk, Document
from docflow.nettoyage import nettoyer


@dataclass(frozen=True, slots=True)
class Resultat:
    """Le résultat du traitement d'un document."""

    document: Document
    chunks: list[Chunk]
    doublon: bool


def traiter_dossier(
    dossier: Path, taille: int = 200, chevauchement: int = 40
) -> Iterator[Resultat]:
    """Traite chaque document du dossier et renvoie, un par un, les résultats."""
    empreintes_vues: set[str] = set()
    for doc in charger_documents(dossier):
        doc = nettoyer(doc)
        if doc.empreinte in empreintes_vues:
            yield Resultat(document=doc, chunks=[], doublon=True)
            continue
        empreintes_vues.add(doc.empreinte)
        chunks = list(decouper(doc, taille=taille, chevauchement=chevauchement))
        yield Resultat(document=doc, chunks=chunks, doublon=False)
