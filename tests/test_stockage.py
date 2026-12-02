"""Tests du stockage SQLite."""

import sqlite3
from pathlib import Path

from docflow.decoupage import decouper
from docflow.modeles import Document, calculer_empreinte
from docflow.stockage import connecter, enregistrer


def fabriquer_document(texte: str, source: str = "a.txt") -> Document:
    return Document(
        source=source,
        texte=texte,
        format="txt",
        taille_octets=len(texte.encode("utf-8")),
        empreinte=calculer_empreinte(texte),
    )


def nb_chunks(conn: sqlite3.Connection, source: str) -> int:
    return conn.execute("SELECT COUNT(*) FROM chunks WHERE source = ?", (source,)).fetchone()[0]


def test_cycle_nouveau_inchange_mis_a_jour(tmp_path: Path):
    conn = connecter(tmp_path / "test.db")

    v1 = fabriquer_document(" ".join(f"mot{i}" for i in range(30)))
    chunks_v1 = list(decouper(v1, taille=10, chevauchement=0))
    assert enregistrer(conn, v1, chunks_v1) == "nouveau"
    assert nb_chunks(conn, "a.txt") == 3

    assert enregistrer(conn, v1, chunks_v1) == "inchangé"

    v2 = fabriquer_document("texte beaucoup plus court")
    assert enregistrer(conn, v2, list(decouper(v2, taille=10, chevauchement=0))) == "mis à jour"
    assert nb_chunks(conn, "a.txt") == 1

    conn.close()


def test_supprimer_un_document_supprime_ses_chunks(tmp_path: Path):
    conn = connecter(tmp_path / "test.db")
    doc = fabriquer_document(" ".join(f"mot{i}" for i in range(30)))
    enregistrer(conn, doc, list(decouper(doc, taille=10, chevauchement=0)))

    with conn:
        conn.execute("DELETE FROM documents WHERE source = ?", ("a.txt",))

    assert nb_chunks(conn, "a.txt") == 0
    conn.close()
