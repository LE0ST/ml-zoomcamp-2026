# Module 8: Neural Networks and Deep Learning

Completed CPU reference experiment for DataTalks.Club's Machine Learning Zoomcamp 2026 Homework 8. The official reference script was run unchanged. The held-out evaluation split and image dataset are not included in this repository.

## Reproduce the reference run

Use the CPU requirements for this homework in an isolated environment. Do not install these pins into the course root environment.

```bash
cd 08-deep-learning
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match -r requirements-cpu.txt
```

`unsafe-best-match` lets uv resolve the official `torch==2.9.0+cpu` build across the CPU PyTorch index and PyPI. These are the assignment's pinned versions, not substitutes.

Download, verify, and extract the fixed dataset:

```bash
curl -fL https://github.com/SVizor42/ML_Zoomcamp/releases/download/straight-curly-data/data.zip -o data.zip
printf '%s  %s\n' '9e53453e3017502f22860cb08558f0cdb343e102fb61feab75960616185e7d67' data.zip | sha256sum --check
unzip -q data.zip
```

The archive extracts into `data/`. Confirm that `data/train` has 800 images and `data/test` has 201; `ImageFolder` must map `curly=0` and `straight=1`. Then run:

```bash
.venv/bin/python reference_train.py --data-dir data
```

The run uses Python 3.11, CPU, two PyTorch threads, seed 42 and deterministic algorithms. It preserves the official architecture, preprocessing, loaders, optimizer, and ten baseline plus ten additional augmented epochs. The model and optimizer carry over between phases. Output histories are written to `runs/reference/`.

## Verified answers

| Question | Raw result | Submitted answer |
| --- | ---: | ---: |
| Q1 — loss function | — | `nn.BCEWithLogitsLoss()` |
| Q2 — trainable parameters | 20073473 | **20073473** |
| Q3 — median baseline training accuracy | 0.808125 | **0.81** |
| Q4 — population SD of baseline training loss | 0.13934083913625106 | **0.139** |
| Q5 — mean augmented evaluation loss | 0.5754194738556496 | **0.575** |
| Q6 — mean of final five augmented evaluation accuracies | 0.7233830845771144 | **0.72** |

Q3–Q6 were calculated from the included ten-epoch JSON histories using the specified median, population standard deviation, and arithmetic means. The parameter count was checked independently, including biases.

## Files

- [`homework.ipynb`](homework.ipynb): executed report, answers, run evidence, and training curves.
- [`reference_train.py`](reference_train.py): official reference script, unchanged.
- [`history_baseline.json`](history_baseline.json), [`history_augmented.json`](history_augmented.json): actual experiment histories.
- [`answers.json`](answers.json), [`training.log`](training.log): verified answers and successful run summary.
- [`training_curves.svg`](training_curves.svg): training accuracy and loss plots.
- [`requirements-cpu.txt`](requirements-cpu.txt), [`dataset_manifest.json`](dataset_manifest.json): official environment pins and dataset metadata.

The dataset archive, extracted images, virtual environments, and caches are excluded by the module `.gitignore`.

## Attribution and provenance

Assignment, dataset manifest, requirements, and reference script are from [DataTalks.Club's official Machine Learning Zoomcamp 2026 Homework 8](https://github.com/DataTalksClub/machine-learning-zoomcamp/tree/9e53195575c1e350e4137e9df093eb77899a5b2d/cohorts/2026/homework/08-deep-learning), pinned to upstream commit `9e53195575c1e350e4137e9df093eb77899a5b2d`. Dataset: [SVizor42/ML_Zoomcamp](https://github.com/SVizor42/ML_Zoomcamp/releases/tag/straight-curly-data). Dataset SHA256: `9e53453e3017502f22860cb08558f0cdb343e102fb61feab75960616185e7d67`.
