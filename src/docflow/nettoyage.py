"""Nettoyage du texte selon son format, puis normalisation commune."""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import replace

from bs4 import BeautifulSoup

from docflow.modeles import Document, calculer_empreinte

# Caractères invisibles à supprimer, et espaces spéciaux à remplacer par un espace normal
INVISIBLES = dict.fromkeys(map(ord, "\u200b\u200e\u200f\u00ad\ufeff"), None)
ESPACES_SPECIAUX = str.maketrans({"\xa0": " ", "\u202f": " ", "\t": " "})

# Motifs Markdown
MD_LIEN = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MD_CODE = re.compile(r"`([^`]+)`")
MD_GRAS_ITALIQUE = re.compile(r"(\*\*|\*)(.+?)\1")
MD_TITRE = re.compile(r"^#{1,6}\s*", flags=re.MULTILINE)
MD_PUCE = re.compile(r"^[*+-]\s+", flags=re.MULTILINE)

# Motifs de normalisation
ESPACES_MULTIPLES = re.compile(r" {2,}")
LIGNES_VIDES = re.compile(r"\n{3,}")


def nettoyer_html(texte: str) -> str:
    """Extrait le texte visible d'une page HTML."""
    soupe = BeautifulSoup(texte, "html.parser")
    for balise in soupe(["script", "style", "nav", "footer"]):
        balise.decompose()
    return soupe.get_text(separator="\n")


def nettoyer_markdown(texte: str) -> str:
    """Retire la syntaxe Markdown en gardant le texte."""
    texte = MD_LIEN.sub(r"\1", texte)
    texte = MD_CODE.sub(r"\1", texte)
    texte = MD_GRAS_ITALIQUE.sub(r"\2", texte)
    texte = MD_TITRE.sub("", texte)
    texte = MD_PUCE.sub("- ", texte)
    return texte


def sans_changement(texte: str) -> str:
    return texte


NETTOYEURS: dict[str, Callable[[str], str]] = {
    "html": nettoyer_html,
    "htm": nettoyer_html,
    "md": nettoyer_markdown,
    "txt": sans_changement,
}


def normaliser(texte: str) -> str:
    """Normalisation commune à tous les formats."""
    texte = unicodedata.normalize("NFC", texte)
    texte = texte.translate(INVISIBLES).translate(ESPACES_SPECIAUX)
    texte = texte.replace("\r\n", "\n").replace("\r", "\n")
    texte = "\n".join(ligne.strip() for ligne in texte.split("\n"))
    texte = ESPACES_MULTIPLES.sub(" ", texte)
    texte = LIGNES_VIDES.sub("\n\n", texte)
    return texte.strip()


def nettoyer(doc: Document) -> Document:
    """Renvoie un NOUVEAU Document dont le texte est nettoyé."""
    nettoyeur = NETTOYEURS.get(doc.format, sans_changement)
    texte = normaliser(nettoyeur(doc.texte))
    return replace(doc, texte=texte, empreinte=calculer_empreinte(texte))
