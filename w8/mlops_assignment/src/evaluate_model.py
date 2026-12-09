import os
import sys
import json
import joblib
import mlflow
import pandas as pd
from sklearn.metrics import accuracy_score,f1_score,classification_report

### paths from the project folder
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST=os.path.join(BASE,"data","test.csv")
MODEL_PATH=os.path.join(BASE,"models","model.pkl")
REPORTS=os.path.join(BASE,"reports")

### the pipeline fails if the model is worse than this
MIN_ACCURACY=float(os.getenv("MIN_ACCURACY","0.85"))

### model from the train step and the test data
model=joblib.load(MODEL_PATH)
df=pd.read_csv(TEST)
X,y=df.drop(columns=["target"]),df["target"]

### metrics on data the model never saw
preds=model.predict(X)
acc=accuracy_score(y,preds)
f1=f1_score(y,preds,average="macro")
print(classification_report(y,preds))
print(f"test accuracy: {acc:.3f} | macro f1: {f1:.3f}")

### save the metrics as a report
os.makedirs(REPORTS,exist_ok=True)
with open(os.path.join(REPORTS,"metrics.json"),"w") as f:
    json.dump({"test_accuracy":acc,"macro_f1":f1,"min_accuracy":MIN_ACCURACY},f,indent=2)

### add the test metrics to the last mlflow run
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI",f"sqlite:///{os.path.join(BASE,'mlflow.db')}"))
runs=mlflow.search_runs(experiment_names=["iris_rf_experiment"],order_by=["start_time DESC"],max_results=1)
if len(runs):
    with mlflow.start_run(run_id=runs.iloc[0]["run_id"]):
        mlflow.log_metric("test_accuracy",acc)
        mlflow.log_metric("test_macro_f1",f1)

### quality gate
if acc<MIN_ACCURACY:
    print(f"FAILED: accuracy {acc:.3f} is lower than {MIN_ACCURACY}")
    sys.exit(1)
print("quality gate passed")
