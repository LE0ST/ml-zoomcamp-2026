# Homework 9: Serverless Deep Learning

This project completes Homework 9 of the **DataTalks.Club Machine Learning Zoomcamp 2026**. It packages the course's frozen hair classifier as an ONNX Runtime inference service and runs the official AWS Lambda Python container locally. The ONNX model is a fixed reference asset; this project does not train or export a replacement model.

## Architecture and inference flow

```text
image URL → RGB decode → 200×200 bilinear resize → ImageNet normalization
          → NCHW float32 tensor → ONNX Runtime (CPU) → straight probability
          → Lambda JSON response
```

The handler accepts either a direct Lambda event or an API Gateway event whose `body` is a JSON string. It returns HTTP status 200, a JSON response body with `straight_probability` and `straight`, and uses a probability threshold of 0.5 for the boolean prediction.

## Reference assets

`asset_manifest.json` is the source of URLs and expected checksums. The ONNX model and its external data must be kept together under their exact filenames. The image/model binaries are intentionally excluded from Git and the Docker build context until downloaded.

| Asset | SHA-256 |
| --- | --- |
| `hair_classifier_v1.onnx` | `2b1adcb51745b73609ac7efebf3b6199483a931ed6dfe35ab925978f4357c2d8` |
| `hair_classifier_v1.onnx.data` | `6ba88582d6098a535f918d9a56ad23800f919ad7bd5aad67e5b2bb3e289e5a7e` |
| `sample.jpeg` | `6b3ae4003b5b6d54b51ee4d5fc5f183126bb1be0bf7066e5a846785fdcbfd2f5` |

Download and verify all three assets with the standard-library script:

```bash
cd 09-serverless
python download_assets.py
sha256sum hair_classifier_v1.onnx hair_classifier_v1.onnx.data sample.jpeg
```

The script downloads to temporary files, verifies each SHA-256 from the manifest, and removes an asset if its checksum does not match.

## Setup and local inference

Use Python 3.12 or newer and `uv` (or Python's built-in `venv` plus pip). The environment is isolated inside this homework directory; the repository root's `pyproject.toml` and `uv.lock` are not used.

```bash
cd 09-serverless
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
python download_assets.py
```

Run the official smoke test:

```bash
.venv/bin/python smoke_test.py
```

The handler's preprocessing converts to RGB, resizes to `(200, 200)` using bilinear interpolation, casts to float32, scales by 255, applies ImageNet channel means `[0.485, 0.456, 0.406]` and standard deviations `[0.229, 0.224, 0.225]`, transposes HWC to NCHW, and adds the batch dimension. Inference uses `CPUExecutionProvider`.

The observed model interface is recorded in [`inference_results.json`](inference_results.json): input `input`, shape `[batch, 3, 200, 200]`, float32; output `output`, a single float probability for the `straight` class. The interface is queried from the loaded ONNX session rather than inferred from a model filename.

## Lambda handler

[`lambda_function.py`](lambda_function.py) is copied from the official assignment. It initializes the ONNX Runtime session at module import, downloads the requested image with a 30-second timeout, preprocesses and runs it, then serializes the response. The same handler is exercised with direct and API Gateway-style events.

## Docker build and invocation

The official [`Dockerfile`](Dockerfile) pins the AWS Lambda Python 3.13 base image by digest and installs the exact packages in [`requirements-lambda.txt`](requirements-lambda.txt). Download and verify assets before building because the Dockerfile copies both model files.

```bash
docker build -t mlzoomcamp-2026-serverless .
docker run --rm -d --name mlzoomcamp-hw09 \
  -p 127.0.0.1:9000:8080 mlzoomcamp-2026-serverless
curl -s -XPOST \
  'http://127.0.0.1:9000/2015-03-31/functions/function/invocations' \
  -H 'Content-Type: application/json' \
  -d '{"image_url":"https://habrastorage.org/webt/yf/_d/ok/yf_dokzqy3vcritme8ggnzqlvwa.jpeg"}'
docker stop mlzoomcamp-hw09
```

The container invokes the same Lambda handler and the same CPU ONNX model as local inference. The local and container values are saved at full precision in `inference_results.json` and compared there. AWS deployment is optional and is not performed by this project.

## Homework answers

Numerical values below are computed from the checksummed sample and model. Raw values and the exact Lambda response are in [`answers.json`](answers.json) and [`inference_results.json`](inference_results.json).

| Question | Answer |
| --- | --- |
| Q1. ONNX output node | `output` |
| Q2. Target image size | `200 × 200` |
| Q3. First normalized R value | `-1.056` (raw `-1.0561692714691162`) |
| Q4. Local ONNX probability | `0.728` (raw `0.7276966571807861`) |
| Q5. Docker runtime base | `public.ecr.aws/lambda/python:3.13` (pinned digest in Dockerfile) |
| Q6. Lambda container probability | `0.728` (raw response `0.727697`) |

## Reproducibility and checks

From this directory, `python download_assets.py` checks or fetches the reference files. Install the pinned local dependencies, then run `python smoke_test.py`, `python -m unittest discover -s tests -v`, and `python validate_results.py`. The Docker image can be rebuilt with the command above. The saved inference record includes raw and rounded values, model graph metadata, the event types exercised, the container response, and the local/container probability difference.

The assets are fixed, but network access is needed to fetch the official image URL during handler and container requests. This local workflow verifies Lambda compatibility; it does not deploy AWS resources. Never publish credentials or private runtime configuration.

## Attribution

Assignment and starter implementation: [DataTalks.Club Machine Learning Zoomcamp 2026, Homework 9](https://github.com/DataTalksClub/machine-learning-zoomcamp/tree/main/cohorts/2026/homework/09-serverless). The model and sample image URLs and checksums are specified in [`asset_manifest.json`](asset_manifest.json).
