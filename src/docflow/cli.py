"""Interface en ligne de commande de docflow."""

from importlib import metadata
from pathlib import Path
from typing import Annotated

import typer

from docflow.pipeline import traiter_dossier

app = typer.Typer(
    help="Préparation de documents pour un système RAG.",
    no_args_is_help=True,
)


@app.command()
def ingest(
    dossier: Annotated[
        Path,
        typer.Argument(
            help="Dossier contenant les documents.",
            exists=True,
            file_okay=False,
            dir_okay=True,
            readable=True,
        ),
    ],
    taille: Annotated[int, typer.Option(help="Taille d'un chunk, en mots.", min=1)] = 200,
    chevauchement: Annotated[
        int, typer.Option(help="Nombre de mots communs entre deux chunks consécutifs.", min=0)
    ] = 40,
    details: Annotated[
        bool, typer.Option("--details", "-d", help="Affiche le détail de chaque chunk.")
    ] = False,
) -> None:
    """Lit, nettoie, déduplique et découpe les documents d'un dossier."""
    if chevauchement >= taille:
        raise typer.BadParameter(
            "doit être strictement inférieur à --taille.", param_hint="--chevauchement"
        )

    nb_documents = nb_doublons = nb_chunks = 0

    for resultat in traiter_dossier(dossier, taille=taille, chevauchement=chevauchement):
        doc = resultat.document
        nb_documents += 1

        if resultat.doublon:
            nb_doublons += 1
            typer.echo(f"{doc.source:<26} doublon ignoré")
            continue

        nb_chunks += len(resultat.chunks)
        typer.echo(f"{doc.source:<26} {doc.nb_mots:>5} mots  {len(resultat.chunks)} chunk(s)")

        if details:
            for c in resultat.chunks:
                typer.echo(f"    [{c.identifiant}] {c.nb_mots:>3} mots : {c.texte[:50]!r}...")

    typer.echo(
        f"\n{nb_documents} document(s), {nb_doublons} doublon(s) ignoré(s), {nb_chunks} chunk(s)."
    )


@app.command()
def version() -> None:
    """Affiche la version de docflow."""
    typer.echo(f"docflow {metadata.version('docflow')}")