# Delivery delay prediction and Slack alerts
## MapleFreight Logistics - Assessment 1 (AML 3303)

## Problem
MapleFreight moves about 8,000 shipments a week across Ontario, Quebec and the Prairies. On-time performance dropped from 94% to 88%, and today a delay is found only when the customer calls, so the company pays service credits and re-deliveries. This project predicts which in-transit shipments will be late (`delivered_late` = 1) and sends an alert to the **#dispatch-alerts** Slack channel while there is still time to re-route or warn the customer.

## Dataset
`maplefreight_delivery_delay_dataset.csv` (included in this repo): 6,035 shipments, 23 columns, about 21% late.

Data quality problems found and fixed:
- 32 full duplicate rows and 3 more rows with a repeated `shipment_id` (6,000 rows after cleaning)
- `service_level` written in two ways ('Standard' and 'standard', etc.), fixed to Standard, Express and Economy
- 40 weights typed in grams (170,900 to 2,999,300 'kg'), divided by 1000
- Missing values in fuel_cost_cad, driver_experience_years, weather_condition and traffic_index, filled **inside the pipeline after the train/test split** (median and most frequent value learned from the training rows only)
- `actual_transit_hours` dropped: it is recorded on delivery, so it is a leak (correlation 0.49 with the target)

## Repository
```
Assignment1/
├── MapleFreight_Delivery_Delay_Prediction_c0966684.ipynb   notebook, run top to bottom with outputs
├── maplefreight_delivery_delay_dataset.csv
├── screenshots/slack_alert.png                              alert in #dispatch-alerts
├── requirements.txt
├── .env.example                                             name of the variable: SLACK_URL
└── .gitignore                                               .env is ignored
```

## How to run
1. Clone the repo and go to the `Assignment1` folder
2. Create an environment and install the packages: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and paste the Incoming Webhook URL of your **#dispatch-alerts** channel in `SLACK_URL`
4. Open `MapleFreight_Delivery_Delay_Prediction_c0966684.ipynb` and run all cells (Kernel > Restart & Run All). The last block sends the alert to Slack

## Key findings
**Drivers of late delivery (EDA):**
| Factor | Late rate |
|---|---|
| Weather: storm / snow / clear | 46.5% / 33.6% / 14.1% |
| Carrier: Contract Owner-Op / PrairieLine / MapleFreight Fleet | 36.0% / 26.4% / 12.8% |
| Stops: 0 / 5 | 12.3% / 29.1% |
| Traffic index: top quarter / bottom quarter | 29.8% / 13.1% |
| Pickup: more than 30 min late / early or on time | about 26% / 14.6% |
| Service: Economy / Express | 26.6% / 15.1% |

**Models (test set, 1,200 shipments, 247 late):**
| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|
| Majority baseline | 0.794 | 0.000 | 0.000 | 0.000 | 0.500 | 0.206 |
| Logistic regression, balanced (0.5) | 0.750 | 0.436 | 0.737 | 0.548 | 0.831 | 0.604 |
| Random forest, first version (0.5) | 0.808 | 0.743 | 0.105 | 0.184 | 0.809 | 0.532 |
| Random forest, tuned (0.5) | 0.810 | 0.548 | 0.437 | 0.486 | 0.817 | 0.550 |
| **Logistic regression, balanced (0.53)** | 0.771 | 0.464 | **0.721** | **0.564** | 0.831 | 0.604 |

- The final model is the **logistic regression with balanced class weights**, chosen by 5-fold cross validation on the training data (CV PR-AUC 0.561 against 0.530 for the tuned random forest)
- The random forest overfits: the first version has 100% training accuracy, and the tuned one still has training F1 0.888 against 0.486 on test
- The most important inputs (permutation importance) are distance, severe weather, traffic index, carrier, number of stops and pickup delay

## Chosen threshold: 0.53
The threshold was chosen with out-of-fold predictions on the training data, using one rule: **catch at least 70% of the late shipments with the best precision possible**. A missed delay costs a service credit and a re-delivery, while a false alarm only costs a call to the carrier, so recall is more important than precision.

On the test set the threshold 0.53 catches 178 of 247 late shipments (recall 0.721) and about half of the alerts are real delays (precision 0.464). It sends 384 alerts for 1,200 shipments; 123 of them are critical (risk >= 0.80) and appear first. If dispatch has less capacity, the `THRESHOLD` variable can be raised.

## Slack alert
The notebook scores the 1,200 test shipments as a batch of in-transit shipments and posts a message with `requests.post(webhook_url, json={"text": message})` to **#dispatch-alerts**. The message has the number of shipments at risk, the number of critical ones, and the ID, destination, carrier and risk of the top 5. The webhook URL is read from `.env` and never appears in the notebook or the repo. See `screenshots/slack_alert.png`.

## Recommendations (summary)
- Review the Contract Owner-Op work first (36.0% late, almost 3 times the own fleet)
- Add buffer time or warn the customer when the forecast is storm or snow (46.5% and 33.6% late)
- Limit the number of stops on Express and Gold shipments (12.3% late with no stops, 29.1% with 5)
- Fix the data at the source: drop-down for service_level, unit check for weight, unique shipment_id

## AI usage
- **Gemini** (first version): I used it to get ideas for the missing value summary, the feature engineering plan, class_weight='balanced' and the feature importance chart. These parts are marked in the notebook with "==> Gemini <==".
  - **Case where the output was wrong:** in the recommendations of my first version I wrote about a carrier called "NorthLine Express". That carrier does not exist in this dataset (the carriers are MapleFreight Fleet, NorthStar Carriers, PrairieLine, QuebecExpress and Contract Owner-Op). I did not check it against my data. Now every recommendation is tied to a number from the notebook.
- **Claude (Claude Code)** (revision after the feedback): I used it to review the notebook against the feedback, move the imputation into a pipeline, add the majority baseline, tune the random forest, choose the threshold with cross validation, build the real Slack alert and rewrite this README.
  - **Case where the output was wrong:** the first EDA chart code it wrote failed with pandas 3 (`rates.index.astype(str)` kept the missing weather value as NaN and matplotlib raised a TypeError). It also first chose the final model by looking at the test table; I changed it so the model is chosen with cross validation on the training data, and the test set is used only once at the end.
