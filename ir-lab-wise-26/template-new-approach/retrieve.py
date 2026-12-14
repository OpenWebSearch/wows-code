#!/usr/bin/env python3
import click
import pyterrier as pt
from pathlib import Path
from tira.third_party_integrations import ensure_pyterrier_is_loaded


def get_index(pt_dataset, dataset_name, output_path):
    index_dir = output_path / "indexes" / dataset_name / "default-text-pt-index"
    if not index_dir.is_dir():
        print("Build new index")
        pt.terrier.IterDictIndexer(str(index_dir.absolute()), meta={'docno' : 100}, verbose=True).index(pt_dataset.get_corpus_iter())

    return pt.IndexFactory.of(str(index_dir.absolute()))


def run_retrieval(output, index, dataset, retrieval_model, text_field_to_retrieve="text"):
    tag = f"pyterrier-{retrieval_model}-on-{text_field_to_retrieve}"
    target_dir = output / "runs" / dataset / tag
    target_file = target_dir / "run.txt.gz"

    if target_file.exists():
        return

    topics = pt.datasets.get_dataset(f"irds:ir-lab-wise-2026/{dataset}").get_topics("title")
    retriever = pt.terrier.Retriever(index, wmodel=retrieval_model)
    target_dir.mkdir(parents=True, exist_ok=True)
    run = retriever(topics)

    pt.io.write_results(run, target_file)

@click.command()
@click.option("--dataset", type=click.Choice(["ir-ws26-agent-topics-20261208-training", "ir-ws26-student-topics-20261214-training", "ir-ws26-radboud-topics-20261214-training"]), required=True, help="The dataset.")
@click.option("--output", type=Path, required=False, default=Path("output"), help="The output directory.")
@click.option("--retrieval-model", type=str, default="BM25", required=False, help="The retrieval model (e.g., BM25, PL2, DirichletLM).")
def main(dataset, retrieval_model, output):
    ensure_pyterrier_is_loaded(is_offline=False)

    pt_dataset = pt.datasets.get_dataset(f"irds:ir-lab-wise-2026/{dataset}")
    
    index = get_index(pt_dataset, dataset, output)
    run_retrieval(output, index, dataset, retrieval_model)
    

if __name__ == '__main__':
    main()

