# An Artifact-Free Approach


Get an overview of all possibilities to execute this baseline via:

```
./retrieve.py --help
```

This should yield an output like:

```
Usage: retrieve.py [OPTIONS]

Options:
  --dataset [ir-ws26-agent-topics-20261208-training|ir-ws26-student-topics-20261214-training|ir-ws26-radboud-topics-20261214-training]
                                  The dataset.  [required]
  --output PATH                   The output directory.
  --retrieval-model TEXT          The retrieval model (e.g., BM25, PL2,
                                  DirichletLM).
  --help                          Show this message and exit.
```

## Upload some run via:

```
tira-cli upload --directory DIRECTORY-WITH-RUN
```

## Run All Variants

We run retrieval via:

```
./retrieve.py --dataset DATASET-ID --output output --retrieval-model BM25
./retrieve.py --dataset DATASET-ID --output output --retrieval-model TF_IDF
./retrieve.py --dataset DATASET-ID --output output --retrieval-model PL2
```
For each run, a directory is created at `output/runs/DATASET-ID`, which includes a `run.txt.gz` file.
After these files are generated, further investigate them by running the `analysis.ipynb` notebook.

## Indexing

Submit the indexing as code submission to tira

```
tira-cli code-submission \
    --path . \
    --task ir-lab-wise-2025 \
    --tira-vm-id ows \
    --dataset spot-check-20251122-training \
    --command '/index.py --dataset $inputDataset --output $outputDir/index --text-field default_text' \
    --dry-run
```
