#!/usr/bin/env python3
"""
Baseline for datasets with `corpus.jsonl.gz` (`docno`/`text` per line) and `queries.jsonl` (`qid`/`query` per line):
indexes the corpus with PyTerrier, retrieves with BM25 (or another Terrier model) and writes `run.txt` and `ir-metadata.yml`.
"""
import re
import tempfile
from pathlib import Path

import click
import pandas as pd
import pyterrier as pt
import yaml
from tira.rest_api_client import Client
from tira.third_party_integrations import ensure_pyterrier_is_loaded
from tirex_tracker import ExportFormat, tracking


REPOSITORY = "https://github.com/tira-io/teaching-ir-with-shared-tasks/tree/main/pyterrier-baseline"


def complete_metadata(metadata_file: Path, data_name: str, name: str, description: str) -> None:
    """Add the fields that the TIRA `run-with-metadata` format requires but the tracker does not know."""
    metadata = yaml.safe_load(metadata_file.read_text()) or {}
    metadata.setdefault("actor", {}).setdefault("team", "teaching-ir-with-shared-tasks")
    metadata.setdefault("implementation", {}).setdefault("source", {}).setdefault("repository", REPOSITORY)
    metadata.setdefault("data", {}).setdefault("test collection", {}).setdefault("name", data_name)
    method = metadata.setdefault("method", {})
    method.setdefault("name", name)
    method.setdefault("description", description)
    metadata_file.write_text(yaml.safe_dump(metadata))


def resolve_dataset(dataset: str) -> Path:
    if Path(dataset).is_dir():
        return Path(dataset)
    return Path(Client().download_dataset(None, dataset))


def documents(corpus_file: Path):
    for chunk in pd.read_json(corpus_file, lines=True, chunksize=10000):
        for _, row in chunk.iterrows():
            yield {"docno": str(row["docno"]), "text": row["text"] or ""}


@click.command()
@click.option("--dataset", type=str, required=True, help="The dataset directory or TIRA dataset id.")
@click.option("--output", type=Path, required=True, help="The output directory.")
@click.option("--retrieval-model", type=str, default="BM25", help="The Terrier retrieval model.")
@click.option("--num-results", type=int, default=1000, help="The number of results per query.")
def main(dataset, output, retrieval_model, num_results):
    ensure_pyterrier_is_loaded()
    data_dir = resolve_dataset(dataset)
    queries = pd.read_json(data_dir / "queries.jsonl", lines=True, dtype={"qid": str})[["qid", "query"]]
    # Terrier's query parser fails on special characters.
    queries["query"] = queries["query"].map(lambda q: re.sub(r"[^\w\s]", " ", q).strip())
    queries = queries[queries["query"] != ""]

    output.mkdir(parents=True, exist_ok=True)
    tag = f"pyterrier-{retrieval_model}"
    description = f"A PyTerrier {retrieval_model} retriever on an index of the document texts with default settings."
    with tempfile.TemporaryDirectory() as index_dir:
        index = pt.terrier.IterDictIndexer(index_dir, meta={"docno": 100}).index(
            documents(data_dir / "corpus.jsonl.gz")
        )
        retriever = pt.terrier.Retriever(index, wmodel=retrieval_model, num_results=num_results)
        with tracking(
            export_file_path=output / "ir-metadata.yml",
            export_format=ExportFormat.IR_METADATA,
            system_description=description,
            system_name=tag,
        ):
            run = retriever(queries)
    pt.io.write_results(run, str(output / "run.txt"), run_name=tag)
    complete_metadata(output / "ir-metadata.yml", Path(dataset).name, tag, description)


if __name__ == "__main__":
    main()
