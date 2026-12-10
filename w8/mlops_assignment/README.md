# MLOps mini project: iris model with MLflow and GitHub Actions

A small project to practice the MLOps loop: train a model, track it with MLflow, check its quality and check data drift, all inside a CI pipeline.

## Structure

```
mlops_assignment/
├── data/
│   ├── train.csv          120 rows of iris (80%)
│   └── test.csv           30 rows of iris (20%), stratified split
├── src/
│   ├── train_model.py     random forest, 5 fold cv, logs to mlflow, saves models/model.pkl
│   ├── evaluate_model.py  test accuracy and f1, quality gate (min 0.85)
│   └── drift_check.py     ks test for each feature, train vs new data
├── requirements.txt
└── README.md
```

The workflow is in `.github/workflows/w8-ci.yml` at the root of the repo, because GitHub only reads workflows from there. It runs only when something in `w8/` changes.

## Run it on your machine

```
pip install -r requirements.txt
python src/train_model.py
python src/evaluate_model.py
python src/drift_check.py
```

To see the runs in MLflow:

```
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

To test that the drift check really fails when the data changes:

```
python src/drift_check.py --simulate
```

## CI pipeline steps

1. Checkout the code
2. Set up Python 3.11 (with pip cache)
3. Install the requirements
4. Train the model
5. Evaluate the model, the job fails if the test accuracy is lower than 0.85
6. Drift check, the job fails if more than half of the features have drift
7. Upload `reports/metrics.json` and `reports/drift.json` as artifacts

## Results on my machine

| Metric | Value |
|---|---|
| cv accuracy (5 folds) | 0.95 |
| train accuracy | 1.00 |
| test accuracy | 0.90 |
| test macro f1 | 0.90 |
| features with drift (test vs train) | 0 of 4 |
| features with drift (simulated) | 4 of 4, the job fails |

## Screenshots

- `../screenshots/mlflow_experiment_runs.png`: runs of the experiment
- `../screenshots/mlflow_run_detail.png`: metrics, params and logged model of the run
- `../screenshots/pipeline_steps_terminal.png`: evaluate and drift steps in the terminal
- `../screenshots/github_actions_ci_passed.png`: the workflow passing on GitHub Actions after the push (all steps green, 53 s)

## Notes

- MLflow 3 saves sklearn models with skops. The random forest uses the type `sklearn.tree._tree.Tree`, so `train_model.py` marks it as trusted. This is ok because we create the model ourselves.
- `mlflow.db`, `mlruns/`, `models/` and `reports/` are created when the scripts run, so they are in `.gitignore`.
