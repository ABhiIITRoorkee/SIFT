# SIFT: Replication Documentation

This document describes the experimental configuration, dataset 
handling, ranking architecture, evaluation protocol, and baseline 
comparability of SIFT.

## 1. Dataset and Application Matching

SIFT uses the publicly available MALib dataset for Android 
third-party library recommendation.

- Dataset: MALib
- Original dataset size reported in the study: 61,722 applications
- Applications matched with descriptions: 44,873
- Number of experimental folds: 5
- Dependency masking settings: 1, 3, and 5
- Default library catalog size in the implementation: 763

MALib repository:
https://github.com/malibdata/MALib-Dataset

The training and evaluation pipeline consumes predefined JSON 
partition files. Existing dependency masks are preserved during 
evaluation. No additional dependency masking or partition 
generation is performed by the training and testing scripts.

The library catalog size is configurable through the `--tpl_range`
argument.

## 2. Experimental Configuration

The following table specifies the default configuration of the 
released implementation.

| Parameter | Default configuration |
|---|---|
| Ranking architecture | Candidate-conditioned attention and fully connected network |
| Library representation | Fixed one-hot encoding |
| Functional representation dimension | 512 |
| Attention heads | 1 |
| Optimizer | Adagrad |
| Loss function | Binary cross-entropy |
| Learning rate | 0.01 |
| Weight decay | 0.0001 |
| Training epochs | 8 |
| Training batch size | 2048 |
| Experimental folds | 0, 1, 2, 3, 4 |
| Masking settings | 1, 3, 5 |
| Maximum stored recommendations | 20 |

The actual experimental configuration can be specified through 
command-line arguments and the corresponding functional feature 
dictionary.

## 3. Representation-Level Comparison

SIFT evaluates three alternative application representations 
using a shared downstream ranking architecture.

| Stage | Representation |
|---|---|
| Stage A | Observed dependency context |
| Stage B | Dependency context and raw-description semantic representation |
| Stage C | Dependency context and source-supported functional representation |

Stage C constructs functional representations using multiple LLM 
extraction runs, consensus filtering, textual-support assessment, 
capability embedding, and support-weighted aggregation.

Textual-support assessment evaluates whether extracted statements 
are supported by application descriptions rather than whether 
their functionality is implemented in application source code.

The functional representation is supplied to the ranking model 
through the precomputed feature dictionary specified by 
`--function_feature_path`.

## 4. Training Independence

Each independent training execution initializes a new ranking 
model and optimizer.

The ranking model uses deterministic one-hot library 
representations rather than pretrained library embeddings. 
Attention projections and ranking parameters are optimized 
using the designated training partition.

Model checkpoints are saved separately for each fold. During 
evaluation, the checkpoint corresponding to the test fold 
is loaded.

The repository provides `run_all_folds.sh` to reproduce 
independent fold-wise training and testing.

```bash
bash run_all_folds.sh cuda
```

The script performs five independent training runs and fifteen 
testing runs across the three dependency masking settings.

## 5. Information Leakage and Data Separation

The training data loader accesses the designated training 
partition and retrieves application-specific functional 
representations.

The ranking architecture does not use:

- Pretrained library embeddings.
- Explicit application-library graph construction.
- Graph-based library embeddings.
- Precomputed library co-occurrence matrices.
- Full-dataset interaction matrices as model inputs.

During inference, recommendation scores are generated using 
observed dependencies, candidate libraries, and application-level 
functional representations.

Held-out dependencies are accessed separately after prediction 
and recorded as evaluation ground truth.

The repository includes a static verification script to audit 
the supplied training and testing partitions.

```bash
python verify_data_leakage.py --folds 0,1,2,3,4 --rms 1,3,5
```

The verification examines:

- Overlap between training and testing application identifiers.
- Held-out dependencies appearing in positive training samples.
- Held-out dependencies appearing in negative training samples.
- Held-out dependencies appearing in training contexts.
- Overlap between observed and removed dependencies.
- Consistency of dependency masking settings.

The generated report is stored at:

`results/data_leakage_report.json`

This audit does not modify the original datasets or require 
model retraining. Its conclusions are limited to the supplied 
partition files and the checks implemented in the script.

## 6. Baseline Comparability and Provenance

The experimental study contains two types of comparisons:

1. Representation-level comparisons between Stages A, B, and C 
   using a shared ranking architecture.

2. Benchmark comparisons between SIFT and existing third-party 
   library recommendation methods, including Atten-TPL.

### Atten-TPL

Reference:

Gao, S., Zhang, L., Wu, K., Wang, Y., and Li, X.
Atten-TPL: A Novel TPL Recommendation Model Based on 
Attention Mechanism.
ACM Transactions on Software Engineering and Methodology.

https://doi.org/10.1145/3786602

Atten-TPL is a function-aware recommendation approach that 
models relationships among observed dependencies, candidate 
libraries, and application functionality.

SIFT differs in its construction of application-level functional 
representations through consensus filtering, textual-support 
assessment, and support-weighted aggregation.

### Baseline Result Provenance

The following table distinguishes the SIFT implementation 
from external benchmark comparisons.

| Method | Result provenance |
|---|---|
| Stage A | Internal representation-level comparison |
| Stage B | Internal representation-level comparison |
| Stage C (SIFT) | Proposed method |
| Atten-TPL | External benchmark; reproduction status not documented |
| Remaining five baselines | External benchmarks; result sources not individually documented |

Identical evaluation conditions across external baselines 
cannot be established from the SIFT ranking implementation 
alone.

The comparison requires verification of application subsets, 
partition assignments, dependency masks, candidate catalogs, 
recommendation cutoffs, and metric implementations.

## 7. Evaluation Protocol

SIFT follows a hide-and-predict evaluation protocol.

Candidate libraries are enumerated from the configured catalog, 
excluding dependencies already observed in the application.

The trained ranking model assigns relevance scores to candidate 
libraries, which are subsequently sorted to produce ranked 
recommendations.

The experimental study reports:

- Precision
- Recall
- F1-score
- Hit-normalized mean average precision (MAPh)
- Catalog coverage

Hit-normalized MAP should be distinguished from conventional 
mean average precision. The exact metric implementations 
used for replication are provided in the evaluation scripts.

## 8. Replication Commands

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the static dataset verification:

```bash
python verify_data_leakage.py --folds 0,1,2,3,4 --rms 1,3,5
```

Run independent fold-wise training and testing:

```bash
bash run_all_folds.sh cuda
```

Run the complete experimental pipeline:

```bash
python main.py --mode all --folds 0,1,2,3,4 --rms 1,3,5 --device cuda
```

## 9. Replication Resources

| File | Purpose |
|---|---|
| `README.md` | Framework overview and usage instructions |
| `REPLICATION.md` | Experimental protocol and replication documentation |
| `build_desc_map.py` | Application-description mapping |
| `encode_pool_weighted.py` | Functional representation construction |
| `model_Plug_TPL.py` | Ranking architecture |
| `train_model.py` | Model training |
| `test_model.py` | Candidate ranking and recommendation generation |
| `metrics.py` | Evaluation metrics |
| `metrics_single_file.py` | Individual recommendation-file evaluation |
| `verify_data_leakage.py` | Static partition verification |
| `run_all_folds.sh` | Independent fold-wise training and testing |
| `main.py` | Experimental pipeline execution |
| `utility/parse_args.py` | Experimental configuration |
| `utility/dataset.py` | Training data loading |
| `utility/transcoding.py` | Input representation construction |

The replication documentation distinguishes implementation 
properties from dataset-level and experimental claims that 
require independent verification.
