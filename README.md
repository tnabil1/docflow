# docflow

[![CI](https://github.com/tnabil1/docflow/actions/workflows/ci.yml/badge.svg)](https://github.com/tnabil1/docflow/actions/workflows/ci.yml)

Document ingestion pipeline for RAG systems. `docflow` reads a folder of text documents, cleans them, removes duplicates, splits them into overlapping chunks with exact source offsets, and stores everything in a database with incremental re-indexing.

It is the first building block of a Retrieval-Augmented Generation project: the chunks it produces are ready to be embedded and indexed for semantic search.

## Features

- **Robust reading**: recursive discovery of `.txt`, `.md` and `.html` files, UTF-8 (with or without BOM) and fallback to legacy Windows encoding (cp1252).
- **Format-aware cleaning**: HTML text extraction (scripts, styles, navigation and footers removed), Markdown syntax stripping, Unicode NFC normalization, removal of invisible characters and non-breaking spaces.
- **Deduplication** of identical content using SHA-256 fingerprints.
- **Chunking** by words with configurable size and overlap, keeping exact character offsets so that answers can cite and highlight their source.
- **Incremental indexing**: each document is classified as new, unchanged or updated; only changed documents are rewritten, with cascading deletion of stale chunks.
- **SQL reporting**: `docflow stats` shows documents per format, real chunk sizes, documents without chunks and duplicated content.
- **Production practices**: CLI built with Typer, configuration through environment variables, structured logging, 44 tests, `ruff`, `mypy --strict`, multi-stage Docker image and GitHub Actions CI.

## Architecture

```
folder ──► read ──► clean ──► deduplicate ──► chunk ──► store (SQLite)
          lecture   nettoyage     pipeline     decoupage   stockage
```

| Module | Responsibility |
|---|---|
| `modeles.py` | Immutable `Document` and `Chunk` data classes |
| `lecture.py` | File discovery and encoding-safe reading |
| `nettoyage.py` | HTML and Markdown cleaning, Unicode normalization |
| `decoupage.py` | Chunking with overlap and character offsets |
| `pipeline.py` | Orchestration (no I/O formatting, reusable from an API) |
| `stockage.py` | SQLite schema and incremental storage |
| `statistiques.py` | SQL statistics on the stored corpus |
| `cli.py` | Command-line interface |

Module names are in French, the author's working language.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/tnabil1/docflow.git
cd docflow
uv sync
uv run docflow ingest exemples --taille 40 --chevauchement 10
uv run docflow stats
```

Run it a second time: every document is reported as `unchanged`. Edit a file and run it again: only that file is updated.

## Docker

```bash
docker compose run --rm docflow          # ingest the sample documents
docker compose run --rm docflow stats    # report on the stored data
```

The image is built in two stages, runs as a non-root user and stores the database in a named volume.

## Configuration

| Option | Environment variable | Default | Description |
|---|---|---|---|
| `--taille` | `DOCFLOW_TAILLE` | 200 | Chunk size, in words |
| `--chevauchement` | `DOCFLOW_CHEVAUCHEMENT` | 40 | Words shared by two consecutive chunks |
| `--base` | `DOCFLOW_BASE` | `docflow.db` | SQLite database file |
| `-v` / `--verbose` | | off | Detailed logs (global option, before the command) |

Command-line options take precedence over environment variables.

## Development

```bash
uv run ruff check && uv run ruff format --check && uv run mypy src && uv run pytest
```

The same checks, plus a Docker build and smoke test, run on every push and pull request.

## Design decisions

- **Generators end to end**: documents and chunks are streamed one at a time, so memory use stays flat regardless of corpus size.
- **Immutable data classes**: documents are never modified in place; cleaning returns a new object. This removes a whole class of shared-state bugs.
- **Exact offsets**: `document.text[chunk.start:chunk.end] == chunk.text` is guaranteed and tested, which makes citations verifiable.
- **Content fingerprints**: SHA-256 of the cleaned text drives both deduplication and incremental indexing, which avoids recomputing embeddings for unchanged documents.
- **Logic separated from presentation**: the pipeline has no `print`; the same code can be called from a web API or a scheduler.

## Known limitations and roadmap

- Duplicates are detected within a single run only. A copy indexed in a later run can enter the database; `docflow stats` reports it. Fix: check fingerprints against the database before inserting.
- Changing the chunk size does not trigger re-indexing, because the fingerprint covers the text only. Fix: include the chunking parameters in the version key.
- Chunk size is measured in words, not model tokens.
- No PDF or DOCX support yet.
- Next steps: PostgreSQL with pgvector, embeddings and semantic search, then a full RAG API with evaluation.