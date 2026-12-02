"""Tests du module de nettoyage."""

from docflow.modeles import Document, calculer_empreinte
from docflow.nettoyage import nettoyer, nettoyer_html, nettoyer_markdown, normaliser


def fabriquer_document(texte: str, format: str = "txt") -> Document:
    return Document(
        source=f"test.{format}",
        texte=texte,
        format=format,
        taille_octets=len(texte.encode("utf-8")),
        empreinte=calculer_empreinte(texte),
    )


def test_normaliser_supprime_les_caracteres_invisibles():
    assert normaliser("Livraison\u200b gratuite") == "Livraison gratuite"


def test_normaliser_remplace_les_espaces_insecables():
    assert normaliser("48\xa0h") == "48 h"


def test_normaliser_fusionne_les_espaces_multiples():
    assert normaliser("300    DH") == "300 DH"


def test_normaliser_unifie_les_accents():
    compose = "caf\u00e9"
    decompose = "cafe\u0301"
    assert normaliser(decompose) == compose


def test_normaliser_limite_les_lignes_vides():
    assert normaliser("a\n\n\n\n\nb") == "a\n\nb"


def test_html_retire_script_et_style():
    html = "<style>p{color:red}</style><p>Bonjour</p><script>alert(1)</script>"
    assert normaliser(nettoyer_html(html)) == "Bonjour"


def test_markdown_garde_le_texte_des_liens():
    assert nettoyer_markdown("Voir [les CGV](https://x.ma).") == "Voir les CGV."


def test_markdown_retire_titres_et_gras():
    assert nettoyer_markdown("## Titre\n**important**") == "Titre\nimportant"


def test_nettoyer_ne_modifie_pas_l_original():
    original = fabriquer_document("<p>Bonjour</p>", format="html")
    propre = nettoyer(original)

    assert original.texte == "<p>Bonjour</p>"
    assert propre.texte == "Bonjour"
    assert propre.empreinte == calculer_empreinte("Bonjour")
    assert propre is not original
