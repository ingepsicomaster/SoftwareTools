### class demo: train a random forest on iris and track it with mlflow
### the full project with the ci pipeline is in the mlops_assignment folder:
### mlops_assignment/
###   data/ train.csv, test.csv
###   src/ train_model.py, evaluate_model.py, drift_check.py
###   requirements.txt, README.md
### and the workflow is in .github/workflows/w8-ci.yml at the root of the repo

import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from mlflow.models.signature import infer_signature

### local tracking database and experiment name
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("iris_rf_experiment")

### iris data, 80% train and 20% test
data=load_iris()
X_train,X_test,y_train,y_test=train_test_split(data.data,data.target,test_size=0.2,random_state=42)

with mlflow.start_run():
    ### train and test the model
    model=RandomForestClassifier(n_estimators=50,random_state=42)
    model.fit(X_train,y_train)
    preds=model.predict(X_test)
    acc=accuracy_score(y_test,preds)

    ### save params, metric and the model with its signature
    mlflow.log_params({"n_estimators":50,"random_state":42})
    mlflow.log_metric("accuracy",acc)
    signature=infer_signature(X_train,preds)
    ### the trees are made by us, so we trust this type
    mlflow.sklearn.log_model(model,name="model",signature=signature,skops_trusted_types=["sklearn.tree._tree.Tree"])

    print("Logged accuracy:",acc)
