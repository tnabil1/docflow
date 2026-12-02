"""Tests du module de découpage."""

import itertools

import pytest

from docflow.decoupage import decouper
from docflow.modeles import Document, calculer_empreinte


def fabriquer_document(texte: str) -> Document:
    return Document(
        source="test.txt",
        texte=texte,
        format="txt",
        taille_octets=len(texte.encode("utf-8")),
        empreinte=calculer_empreinte(texte),
    )


def texte_de_n_mots(n: int) -> str:
    return " ".join(f"mot{i}" for i in range(n))


def test_document_vide_ne_produit_aucun_chunk():
    assert list(decouper(fabriquer_document(""))) == []


def test_document_court_produit_un_seul_chunk():
    doc = fabriquer_document(texte_de_n_mots(5))
    chunks = list(decouper(doc, taille=10, chevauchement=2))
    assert len(chunks) == 1
    assert chunks[0].texte == doc.texte


def test_positions_correspondent_au_texte():
    doc = fabriquer_document("Premier paragraphe.\n\n" + texte_de_n_mots(100))
    for c in decouper(doc, taille=20, chevauchement=5):
        assert doc.texte[c.debut : c.fin] == c.texte


def test_chevauchement_entre_chunks_consecutifs():
    doc = fabriquer_document(texte_de_n_mots(100))
    chunks = list(decouper(doc, taille=20, chevauchement=5))
    for avant, apres in itertools.pairwise(chunks):
        assert avant.texte.split()[-5:] == apres.texte.split()[:5]


def test_aucun_mot_n_est_perdu():
    doc = fabriquer_document(texte_de_n_mots(97))
    mots_couverts: set[str] = set()
    for c in decouper(doc, taille=20, chevauchement=5):
        mots_couverts.update(c.texte.split())
    assert mots_couverts == set(doc.texte.split())


def test_identifiants_uniques_et_positions_continues():
    doc = fabriquer_document(texte_de_n_mots(100))
    chunks = list(decouper(doc, taille=20, chevauchement=5))
    assert [c.position for c in chunks] == list(range(len(chunks)))
    assert len({c.identifiant for c in chunks}) == len(chunks)


@pytest.mark.parametrize(
    ("nb_mots", "taille", "chevauchement", "attendu"),
    [
        (10, 10, 0, 1),
        (11, 10, 0, 2),
        (100, 40, 10, 3),
        (125, 40, 10, 4),
    ],
)
def test_nombre_de_chunks(nb_mots, taille, chevauchement, attendu):
    doc = fabriquer_document(texte_de_n_mots(nb_mots))
    chunks = list(decouper(doc, taille=taille, chevauchement=chevauchement))
    assert len(chunks) == attendu


@pytest.mark.parametrize(
    ("taille", "chevauchement"),
    [(0, 0), (-5, 0), (10, 10), (10, 15), (10, -1)],
)
def test_reglages_invalides_levent_une_erreur(taille, chevauchement):
    doc = fabriquer_document(texte_de_n_mots(50))
    with pytest.raises(ValueError):
        list(decouper(doc, taille=taille, chevauchement=chevauchement))
