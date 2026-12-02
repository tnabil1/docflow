"""Stockage des documents et des chunks dans une base SQLite."""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from docflow.modeles import Chunk, Document

Statut = Literal["nouveau", "inchangé", "mis à jour"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    source        TEXT PRIMARY KEY,
    empreinte     TEXT NOT NULL,
    format        TEXT NOT NULL,
    taille_octets INTEGER NOT NULL,
    nb_mots       INTEGER NOT NULL,
    texte         TEXT NOT NULL,
    indexe_le     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
    source      TEXT NOT NULL REFERENCES documents(source) ON DELETE CASCADE,
    position    INTEGER NOT NULL,
    identifiant TEXT NOT NULL,
    texte       TEXT NOT NULL,
    debut       INTEGER NOT NULL,
    fin         INTEGER NOT NULL,
    nb_mots     INTEGER NOT NULL,
    PRIMARY KEY (source, position)
);

CREATE INDEX IF NOT EXISTS idx_documents_empreinte ON documents(empreinte);
"""


def connecter(chemin: Path) -> sqlite3.Connection:
    """Ouvre la base (la crée si besoin) et s'assure que les tables existent."""
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def enregistrer(conn: sqlite3.Connection, doc: Document, chunks: list[Chunk]) -> Statut:
    """Enregistre un document et ses chunks, seulement s'il est nouveau ou a changé."""
    ligne = conn.execute(
        "SELECT empreinte FROM documents WHERE source = ?", (doc.source,)
    ).fetchone()

    if ligne is not None and ligne["empreinte"] == doc.empreinte:
        return "inchangé"

    statut: Statut = "nouveau" if ligne is None else "mis à jour"
    maintenant = datetime.now(UTC).isoformat()

    with conn:
        conn.execute("DELETE FROM documents WHERE source = ?", (doc.source,))
        conn.execute(
            "INSERT INTO documents (source, empreinte, format, taille_octets, nb_mots, texte, indexe_le) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                doc.source,
                doc.empreinte,
                doc.format,
                doc.taille_octets,
                doc.nb_mots,
                doc.texte,
                maintenant,
            ),
        )
        conn.executemany(
            "INSERT INTO chunks (source, position, identifiant, texte, debut, fin, nb_mots) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (c.source, c.position, c.identifiant, c.texte, c.debut, c.fin, c.nb_mots)
                for c in chunks
            ],
        )
    return statut
