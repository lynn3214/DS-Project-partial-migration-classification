# Technical Pilot Report

Environment: `nussem1` (scikit-learn 1.7.1, pytest 8.4.2, pandas 2.3.1).

Command: `conda run -n nussem1 python -m pytest -q tests/post_proposal`

Result: **5 passed**. Tests cover group overlap rejection, explicit Brier calculation, train-only prevalence baseline, validation-extreme predictor values with training-fitted preprocessing, missing-value imputation, separate sample-weight arguments, and one-class training-fold rejection. The pipeline implements prevalence and logistic regression feature-set evaluation but was tested only on synthetic data. No real candidate dataset was modeled or evaluated, no splits were frozen, and test metrics are not scientific results.

Code: `scripts/post_proposal/evaluation/pipeline.py`; tests: `tests/post_proposal/test_pipeline.py`. Split indices are inputs to the evaluator; policy remains caller-defined. The code does not implement fold generation or a final protocol.
