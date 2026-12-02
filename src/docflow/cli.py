"""Interface en ligne de commande de docflow."""

from collections import Counter
from contextlib import closing
from importlib import metadata
from pathlib import Path
from typing import Annotated

import typer

from docflow.pipeline import traiter_dossier
from docflow.stockage import connecter, enregistrer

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
    base: Annotated[Path, typer.Option(help="Fichier de la base SQLite.")] = Path("docflow.db"),
) -> None:
    """Lit, nettoie, déduplique, découpe et enregistre les documents d'un dossier."""
    if chevauchement >= taille:
        raise typer.BadParameter(
            "doit être strictement inférieur à --taille.", param_hint="--chevauchement"
        )

    nb_documents = nb_doublons = nb_chunks = 0
    statuts: Counter[str] = Counter()

    with closing(connecter(base)) as conn:
        for resultat in traiter_dossier(dossier, taille=taille, chevauchement=chevauchement):
            doc = resultat.document
            nb_documents += 1

            if resultat.doublon:
                nb_doublons += 1
                typer.echo(f"{doc.source:<26} doublon ignoré")
                continue

            statut = enregistrer(conn, doc, resultat.chunks)
            statuts[statut] += 1
            nb_chunks += len(resultat.chunks)
            typer.echo(
                f"{doc.source:<26} {doc.nb_mots:>5} mots  {len(resultat.chunks)} chunk(s)  [{statut}]"
            )

            if details:
                for c in resultat.chunks:
                    typer.echo(f"    [{c.identifiant}] {c.nb_mots:>3} mots : {c.texte[:50]!r}...")

    typer.echo(
        f"\n{nb_documents} document(s), {nb_doublons} doublon(s) ignoré(s), {nb_chunks} chunk(s)."
    )
    typer.echo(
        f"Base {base} : {statuts['nouveau']} nouveau(x), "
        f"{statuts['mis à jour']} mis à jour, {statuts['inchangé']} inchangé(s)."
    )


@app.command()
def version() -> None:
    """Affiche la version de docflow."""
    typer.echo(f"docflow {metadata.version('docflow')}")