"""Statistiques sur le contenu de la base, calculées en SQL."""

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Statistiques:
    """Résumé de l'état de la base."""

    nb_documents: int
    nb_chunks: int
    total_mots: int
    dernier_index: str | None
    par_format: list[tuple[str, int, int]]
    mots_par_chunk_moyenne: float
    mots_par_chunk_min: int
    mots_par_chunk_max: int
    seuil_petit: int
    petits_chunks: int
    plus_longs: list[tuple[str, int, int]]
    sans_chunk: list[str]
    doublons: list[tuple[int, str]]


def calculer_statistiques(
    conn: sqlite3.Connection, limite: int = 5, seuil_petit: int = 10
) -> Statistiques:
    """Calcule toutes les statistiques de la base en quelques requêtes SQL."""
    totaux = conn.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM documents)                  AS nb_documents,
            (SELECT COUNT(*) FROM chunks)                     AS nb_chunks,
            (SELECT COALESCE(SUM(nb_mots), 0) FROM documents) AS total_mots,
            (SELECT MAX(indexe_le) FROM documents)            AS dernier_index
        """
    ).fetchone()

    tailles = conn.execute(
        """
        SELECT
            COALESCE(AVG(nb_mots), 0) AS moyenne,
            COALESCE(MIN(nb_mots), 0) AS mini,
            COALESCE(MAX(nb_mots), 0) AS maxi
        FROM chunks
        """
    ).fetchone()

    petits = conn.execute(
        "SELECT COUNT(*) FROM chunks WHERE nb_mots < ?", (seuil_petit,)
    ).fetchone()[0]

    par_format = conn.execute(
        """
        SELECT format, COUNT(*) AS nb, SUM(nb_mots) AS mots
        FROM documents
        GROUP BY format
        ORDER BY nb DESC, format
        """
    ).fetchall()

    plus_longs = conn.execute(
        """
        SELECT d.source, d.nb_mots, COUNT(c.position) AS nb_chunks
        FROM documents d
        LEFT JOIN chunks c ON c.source = d.source
        GROUP BY d.source
        ORDER BY d.nb_mots DESC, d.source
        LIMIT ?
        """,
        (limite,),
    ).fetchall()

    sans_chunk = conn.execute(
        """
        SELECT d.source
        FROM documents d
        LEFT JOIN chunks c ON c.source = d.source
        WHERE c.source IS NULL
        ORDER BY d.source
        """
    ).fetchall()

    doublons = conn.execute(
        """
        SELECT COUNT(*) AS nb, GROUP_CONCAT(source, ', ') AS sources
        FROM documents
        GROUP BY empreinte
        HAVING COUNT(*) > 1
        ORDER BY nb DESC
        """
    ).fetchall()

    return Statistiques(
        nb_documents=totaux["nb_documents"],
        nb_chunks=totaux["nb_chunks"],
        total_mots=totaux["total_mots"],
        dernier_index=totaux["dernier_index"],
        par_format=[tuple(ligne) for ligne in par_format],
        mots_par_chunk_moyenne=tailles["moyenne"],
        mots_par_chunk_min=tailles["mini"],
        mots_par_chunk_max=tailles["maxi"],
        seuil_petit=seuil_petit,
        petits_chunks=petits,
        plus_longs=[tuple(ligne) for ligne in plus_longs],
        sans_chunk=[ligne["source"] for ligne in sans_chunk],
        doublons=[tuple(ligne) for ligne in doublons],
    )
