"""Interface en ligne de commande de docflow."""

import logging
from collections import Counter
from contextlib import closing
from importlib import metadata
from pathlib import Path
from typing import Annotated

import typer

from docflow.pipeline import traiter_dossier
from docflow.statistiques import calculer_statistiques
from docflow.stockage import connecter, enregistrer

app = typer.Typer(
    help="Préparation de documents pour un système RAG.",
    no_args_is_help=True,
)


@app.callback()
def configurer(
    verbeux: Annotated[
        bool, typer.Option("--verbose", "-v", help="Affiche les journaux détaillés.")
    ] = False,
) -> None:
    """Préparation de documents pour un système RAG."""
    logging.basicConfig(
        level=logging.DEBUG if verbeux else logging.WARNING,
        format="%(asctime)s %(levelname)-7s %(name)s : %(message)s",
        datefmt="%H:%M:%S",
        force=True,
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
    taille: Annotated[
        int, typer.Option(help="Taille d'un chunk, en mots.", min=1, envvar="DOCFLOW_TAILLE")
    ] = 200,
    chevauchement: Annotated[
        int,
        typer.Option(
            help="Nombre de mots communs entre deux chunks consécutifs.",
            min=0,
            envvar="DOCFLOW_CHEVAUCHEMENT",
        ),
    ] = 40,
    details: Annotated[
        bool, typer.Option("--details", "-d", help="Affiche le détail de chaque chunk.")
    ] = False,
    base: Annotated[
        Path, typer.Option(help="Fichier de la base SQLite.", envvar="DOCFLOW_BASE")
    ] = Path("docflow.db"),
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
def stats(
    base: Annotated[
        Path,
        typer.Option(
            help="Fichier de la base SQLite.", exists=True, dir_okay=False, envvar="DOCFLOW_BASE"
        ),
    ] = Path("docflow.db"),
    limite: Annotated[
        int, typer.Option(help="Nombre de documents les plus longs à afficher.", min=1)
    ] = 5,
) -> None:
    """Affiche des statistiques sur le contenu de la base."""
    with closing(connecter(base)) as conn:
        s = calculer_statistiques(conn, limite=limite)

    typer.echo(f"Base : {base}")
    typer.echo(f"Dernière indexation : {s.dernier_index or 'jamais'}")
    typer.echo(
        f"\n{s.nb_documents} document(s), {s.nb_chunks} chunk(s), {s.total_mots} mots au total."
    )

    typer.echo("\nPar format :")
    for fmt, nb, mots in s.par_format:
        typer.echo(f"  {fmt:<6} {nb:>4} document(s)  {mots:>7} mots")

    typer.echo("\nTaille des chunks (en mots) :")
    typer.echo(
        f"  moyenne {s.mots_par_chunk_moyenne:.1f}, "
        f"min {s.mots_par_chunk_min}, max {s.mots_par_chunk_max}"
    )
    typer.echo(f"  {s.petits_chunks} chunk(s) de moins de {s.seuil_petit} mots")

    typer.echo(f"\nLes {limite} documents les plus longs :")
    for source, nb_mots, nb_chunks in s.plus_longs:
        typer.echo(f"  {source:<26} {nb_mots:>6} mots  {nb_chunks:>3} chunk(s)")

    if s.sans_chunk:
        typer.echo("\nAttention, documents sans aucun chunk (invisibles pour la recherche) :")
        for source in s.sans_chunk:
            typer.echo(f"  {source}")

    if s.doublons:
        typer.echo("\nContenus en double dans la base :")
        for nb, sources in s.doublons:
            typer.echo(f"  {nb} copies : {sources}")


@app.command()
def version() -> None:
    """Affiche la version de docflow."""
    typer.echo(f"docflow {metadata.version('docflow')}")
