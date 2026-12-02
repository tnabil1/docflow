"""Tests des statistiques."""

import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest

from docflow.decoupage import decouper
from docflow.modeles import Document, calculer_empreinte
from docflow.statistiques import calculer_statistiques
from docflow.stockage import connecter, enregistrer

TRENTE_MOTS = " ".join(f"mot{i}" for i in range(30))


def fabriquer_document(texte: str, source: str) -> Document:
    return Document(
        source=source,
        texte=texte,
        format=source.rsplit(".", 1)[1],
        taille_octets=len(texte.encode("utf-8")),
        empreinte=calculer_empreinte(texte),
    )


@pytest.fixture
def conn(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    connexion = connecter(tmp_path / "test.db")
    for source, texte in [
        ("a.txt", TRENTE_MOTS),
        ("b.txt", TRENTE_MOTS),
        ("c.md", "un deux trois"),
        ("vide.txt", ""),
    ]:
        doc = fabriquer_document(texte, source)
        enregistrer(connexion, doc, list(decouper(doc, taille=10, chevauchement=0)))
    yield connexion
    connexion.close()


def test_totaux(conn: sqlite3.Connection):
    s = calculer_statistiques(conn)
    assert (s.nb_documents, s.nb_chunks, s.total_mots) == (4, 7, 63)
    assert s.dernier_index is not None


def test_par_format(conn: sqlite3.Connection):
    s = calculer_statistiques(conn)
    assert s.par_format == [("txt", 3, 60), ("md", 1, 3)]


def test_taille_des_chunks(conn: sqlite3.Connection):
    s = calculer_statistiques(conn, seuil_petit=5)
    assert s.mots_par_chunk_moyenne == pytest.approx(9.0)
    assert (s.mots_par_chunk_min, s.mots_par_chunk_max) == (3, 10)
    assert s.petits_chunks == 1


def test_plus_longs_et_documents_sans_chunk(conn: sqlite3.Connection):
    s = calculer_statistiques(conn, limite=2)
    assert s.plus_longs == [("a.txt", 30, 3), ("b.txt", 30, 3)]
    assert s.sans_chunk == ["vide.txt"]


def test_doublons_en_base(conn: sqlite3.Connection):
    s = calculer_statistiques(conn)
    assert len(s.doublons) == 1
    nb, sources = s.doublons[0]
    assert nb == 2
    assert sorted(sources.split(", ")) == ["a.txt", "b.txt"]


def test_base_vide(tmp_path: Path):
    conn = connecter(tmp_path / "vide.db")
    s = calculer_statistiques(conn)
    conn.close()
    assert (s.nb_documents, s.nb_chunks, s.total_mots) == (0, 0, 0)
    assert s.par_format == []
    assert s.mots_par_chunk_moyenne == 0
    assert s.dernier_index is None
