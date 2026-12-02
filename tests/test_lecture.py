"""Tests du module de lecture."""

import logging
from pathlib import Path

from docflow.lecture import lire_texte, trouver_fichiers


def test_trouver_fichiers_filtre_et_parcourt_les_sous_dossiers(tmp_path: Path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "sous").mkdir()
    (tmp_path / "sous" / "b.MD").write_text("b", encoding="utf-8")
    (tmp_path / "image.jpg").write_bytes(b"\xff\xd8")
    (tmp_path / ".cache").mkdir()
    (tmp_path / ".cache" / "c.txt").write_text("c", encoding="utf-8")

    trouves = [p.relative_to(tmp_path).as_posix() for p in trouver_fichiers(tmp_path)]

    assert trouves == ["a.txt", "sous/b.MD"]


def test_lire_texte_utf8(tmp_path: Path):
    fichier = tmp_path / "f.txt"
    fichier.write_text("Délai : 48 h", encoding="utf-8")
    assert lire_texte(fichier) == "Délai : 48 h"


def test_lire_texte_retire_le_bom(tmp_path: Path):
    fichier = tmp_path / "f.csv"
    fichier.write_bytes("\ufeffid,nom".encode("utf-8"))
    assert lire_texte(fichier) == "id,nom"


def test_lire_texte_ancien_encodage_windows(tmp_path: Path):
    fichier = tmp_path / "f.txt"
    fichier.write_bytes("café et thé".encode("cp1252"))
    assert lire_texte(fichier) == "café et thé"


def test_lecture_non_utf8_journalise_un_avertissement(tmp_path: Path, caplog):
    fichier = tmp_path / "f.txt"
    fichier.write_bytes("café".encode("cp1252"))

    with caplog.at_level(logging.WARNING):
        lire_texte(fichier)

    assert "cp1252" in caplog.text
