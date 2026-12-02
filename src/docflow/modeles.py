"""Structures de données du pipeline."""

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone


def calculer_empreinte(texte: str) -> str:
    """Empreinte SHA-256 du texte : identique pour un contenu identique, sur toute machine."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Document:
    """Un document lu depuis le disque, prêt à être nettoyé puis découpé."""

    source: str
    texte: str
    format: str
    taille_octets: int
    empreinte: str
    lu_le: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def nb_caracteres(self) -> int:
        return len(self.texte)

    @property
    def nb_mots(self) -> int:
        return len(self.texte.split())