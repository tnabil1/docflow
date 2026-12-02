"""Tests de l'interface en ligne de commande."""

from pathlib import Path

from typer.testing import CliRunner

from docflow.cli import app

runner = CliRunner()


def preparer_dossier(dossier: Path) -> None:
    (dossier / "a.txt").write_text("Délai de livraison : 48 h.", encoding="utf-8")
    (dossier / "b.txt").write_text("Délai de livraison : 48 h.", encoding="utf-8")
    (dossier / "c.md").write_text("# Retours\n\nSous **14 jours**.", encoding="utf-8")


def test_ingest_compte_documents_doublons_et_chunks(tmp_path: Path):
    preparer_dossier(tmp_path)
    resultat = runner.invoke(
        app, ["ingest", str(tmp_path), "--taille", "10", "--chevauchement", "2"]
    )

    assert resultat.exit_code == 0
    assert "b.txt" in resultat.output
    assert "doublon ignoré" in resultat.output
    assert "3 document(s), 1 doublon(s) ignoré(s), 2 chunk(s)." in resultat.output


def test_chevauchement_superieur_ou_egal_a_la_taille_est_refuse(tmp_path: Path):
    preparer_dossier(tmp_path)
    resultat = runner.invoke(
        app, ["ingest", str(tmp_path), "--taille", "10", "--chevauchement", "10"]
    )
    assert resultat.exit_code == 2


def test_dossier_inexistant_est_refuse(tmp_path: Path):
    resultat = runner.invoke(app, ["ingest", str(tmp_path / "absent")])
    assert resultat.exit_code == 2


def test_version():
    resultat = runner.invoke(app, ["version"])
    assert resultat.exit_code == 0
    assert resultat.output.startswith("docflow ")


def test_stats_apres_ingestion(tmp_path: Path):
    preparer_dossier(tmp_path)
    base = str(tmp_path / "test.db")
    runner.invoke(
        app, ["ingest", str(tmp_path), "--taille", "10", "--chevauchement", "2", "--base", base]
    )

    resultat = runner.invoke(app, ["stats", "--base", base])

    assert resultat.exit_code == 0
    assert "2 document(s), 2 chunk(s)" in resultat.output
    assert "Par format :" in resultat.output


def test_stats_refuse_une_base_inexistante(tmp_path: Path):
    resultat = runner.invoke(app, ["stats", "--base", str(tmp_path / "absente.db")])
    assert resultat.exit_code == 2


def test_configuration_par_variables_d_environnement(tmp_path: Path):
    preparer_dossier(tmp_path)
    env = {
        "DOCFLOW_TAILLE": "10",
        "DOCFLOW_CHEVAUCHEMENT": "2",
        "DOCFLOW_BASE": str(tmp_path / "env.db"),
    }

    resultat = runner.invoke(app, ["ingest", str(tmp_path)], env=env)

    assert resultat.exit_code == 0
    assert (tmp_path / "env.db").exists()
