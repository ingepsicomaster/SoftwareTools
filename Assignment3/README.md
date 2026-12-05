# StayWise: Airbnb nightly price prediction with MLflow and AWS S3

## Project overview

StayWise is a vacation rental platform. Hosts set their nightly prices by hand, and similar listings often have very different prices. This project builds a model that predicts the nightly price of a listing from its location, room type, availability and reviews, so that hosts can start from a competitive price.

The objectives are:

1. Read the listings dataset from AWS S3.
2. Clean the data and handle missing values and outliers, with each decision justified by a comparison.
3. Compare a baseline with several regression models, using the same preprocessing and the same validation.
4. Track every run in MLflow and register the best model in the Model Registry.

### Results

| Model | CV MAE (USD) | Test MAE (USD) | Test RMSE (USD) | Test R2 |
|---|---|---|---|---|
| Median baseline | 75.38 | 75.12 | 127.68 | -0.095 |
| Linear regression, log price | 53.60 | 53.77 | 102.65 | 0.292 |
| Random forest, limited depth | 49.45 | 49.07 | 95.02 | 0.393 |
| **Gradient boosting, learning rate 0.1 (champion)** | **49.23** | **48.93** | **94.35** | **0.402** |

The champion cuts the error of the median baseline by about 35% (from 75.12 to 48.93 USD of mean absolute error per listing). It was chosen with cross validation on the training set. The test set was used once, to confirm the choice.

## Repository structure

```
Assignment3/
├── README.md                     this file
├── requirements.txt              pinned Python packages
├── .env.example                  names of the environment variables (no values)
├── .gitignore                    excludes secrets, data, the virtual environment and MLflow files
├── docs/
│   └── data_dictionary.md        meaning of each column of the dataset
├── notebooks/
│   └── airbnb_pricing.ipynb      full workflow: S3 access, cleaning, features, models, MLflow
├── src/
│   └── s3_access.py              reads the S3 settings from .env and reads the object metadata
├── data/
│   └── raw/                      local copy of the data (not committed)
├── reports/
│   └── figures/                  screenshots of the MLflow UI
├── mlflow.db                     MLflow tracking store (not committed)
└── mlartifacts/                  MLflow model artifacts (not committed)
```

## Setup and execution

1. Create and activate a virtual environment, then install the packages:

   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Create the `.env` file from the template and fill in your own AWS values:

   ```
   copy .env.example .env
   ```

   The variables are `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, `S3_BUCKET` and `S3_KEY`. Never commit this file.

3. Upload the raw dataset to S3 (the key must match `S3_KEY`):

   ```
   aws s3 cp listings.csv s3://YOUR-BUCKET/airbnb/raw_data/listings.csv
   ```

4. Run the notebook from top to bottom: open `notebooks/airbnb_pricing.ipynb` in Jupyter or VS Code and choose "Run All". The notebook reads the data directly from S3, so the CSV is not stored in the repo. The seed is fixed (42), so the results repeat.

5. Open the MLflow UI to see the runs and the registry:

   ```
   mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
   ```

   Then open http://127.0.0.1:5000 in the browser.

## Workflow

The notebook follows these sections:

0. **Setup:** imports and the S3 helper module.
1. **Data access from S3:** reads the object metadata.
2. **Data loading and first review:** loads the CSV, checks the structure, duplicates, missing values and value rules.
3. **Cleaning:** removes zero prices, fills missing names and host names, and fills the review fields.
4. **Outliers:** caps the high prices at the 99th percentile and removes stays longer than 365 nights.
5. **Feature engineering:** adds the distance to Times Square and selects the final features.
6. **Preparation:** train and test split (80/20), scaling and one hot encoding inside a pipeline, and the median baseline.
7. **Modelling:** linear regression on the raw and log price, random forest, and gradient boosting, all with cross validation.
8. **Final evaluation and MLflow:** test set evaluation, run logging, and registration of the champion model.

### Key decisions

| Decision | Options compared | Result that decided it |
|---|---|---|
| Zero prices (11 rows) | Keep, drop, replace with room median | Drop: a price of 0 is not a real rate, and the mean changes by less than 0.05 USD in every option |
| High prices | Keep, IQR fence, 99th percentile drop, 99th percentile cap | Cap: keeps all rows and cuts the standard deviation from 240 to 122 |
| Neighbourhood | Neighbourhood group (4 columns), neighbourhood (220 columns) | Neighbourhood group: 106 neighbourhoods have fewer than 30 listings |
| Target | Raw price, log price | Log price: MAE 53.60 against 59.87 |
| Model | Linear, random forest, gradient boosting | Gradient boosting: lowest CV MAE (49.23) and test MAE (48.93) |
| Model selection | Test MAE, CV MAE | CV MAE: the test set is kept for the final check |

## MLflow

- **Experiment:** `airbnb_pricing`. Each candidate is one run with its hyperparameters, cross validation metrics (`cv_mae`, `cv_rmse`, `cv_r2`), test metrics (`test_mae`, `test_rmse`, `test_r2`) and the fitted pipeline.
- **Model registry:** `airbnb_price_model`, version 2, with the alias `champion`. Loading `models:/airbnb_price_model@champion` gives the same test MAE as the notebook (48.93).
- **Model format:** the models are saved with `cloudpickle`, because MLflow's default format rejects the tree structures of the random forest and gradient boosting models. Only load model files from this project.

### MLflow screenshots

The screenshots below were taken from the MLflow UI (version 3.18.0) with `mlflow ui` pointed at the project's `mlflow.db`.

**Experiment runs.** The three candidates of the `airbnb_pricing` experiment. The gradient boosting run is linked to `airbnb_price_model` version 2.

![MLflow experiment runs](reports/figures/mlflow2_runs.png)

**Metrics and parameters of the champion.** Cross validation and test metrics of the `gb lr 0.1` run, with its 26 logged parameters.

![Metrics of the gradient boosting run](reports/figures/mlflow3_run_metrics.png)

**Model registry.** `airbnb_price_model` with the `champion` alias on version 2.

![Model registry](reports/figures/mlflow_registered_model.png)

## Key insights

- **Location is a strong driver.** Manhattan has a median price of 150 USD, against 65 to 90 USD in the other boroughs. The distance to Times Square has a Spearman correlation of -0.457 with the price, the strongest of the location variables. I did not measure the relative weight of location against the other features.
- **Prices are skewed.** The raw price has a skewness of 19.1 and a few listings above 1,000 USD. The log target and the cap at the 99th percentile make the model more stable.
- **Missing reviews are structural.** The 10,051 listings without a monthly review rate are exactly the listings with zero reviews, so filling them with 0 is not a guess.
- **A baseline is essential.** The median baseline has an MAE of 75 USD. Any model that does not beat it is not useful.
- **The error is still large.** The champion has an R2 of 0.40, so most of the variation in prices is not explained by these features. The dataset has no information about the quality of the listing, which is a likely reason for the remaining error.

## Limitations

- The dataset has no information about the listing quality, photos or amenities, so the model cannot price a property that is better or worse than its neighbours.
- The gap between gradient boosting and the random forest is small (0.22 USD in CV MAE), so the choice between them is not strong.
- The MLflow store is local (SQLite). To share the registry, the store and the artifacts would need a shared server or an S3 artifact location.
