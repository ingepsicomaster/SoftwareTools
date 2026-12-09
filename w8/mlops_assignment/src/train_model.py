import os
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.models.signature import infer_signature
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score

### paths from the project folder
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAIN=os.path.join(BASE,"data","train.csv")
MODEL_DIR=os.path.join(BASE,"models")
MODEL_PATH=os.path.join(MODEL_DIR,"model.pkl")

### mlflow writes to a local sqlite file if nothing else is set
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI",f"sqlite:///{os.path.join(BASE,'mlflow.db')}"))
mlflow.set_experiment("iris_rf_experiment")

### model settings
PARAMS={"n_estimators":50,"max_depth":5,"random_state":42}

### read the train data, target is the label
df=pd.read_csv(TRAIN)
X,y=df.drop(columns=["target"]),df["target"]

with mlflow.start_run(run_name="ci_train"):
    model=RandomForestClassifier(**PARAMS)

    ### 5 fold cross validation on the train data
    cv_acc=cross_val_score(model,X,y,cv=5,scoring="accuracy").mean()
    model.fit(X,y)
    train_acc=accuracy_score(y,model.predict(X))

    ### params, metrics and the model in mlflow
    mlflow.log_params(PARAMS)
    mlflow.log_metric("cv_accuracy",cv_acc)
    mlflow.log_metric("train_accuracy",train_acc)
    signature=infer_signature(X,model.predict(X))
    ### the trees are made by us, so we trust this type
    mlflow.sklearn.log_model(model,name="model",signature=signature,input_example=X.head(3),skops_trusted_types=["sklearn.tree._tree.Tree"])

    ### local copy for the evaluate step
    os.makedirs(MODEL_DIR,exist_ok=True)
    joblib.dump(model,MODEL_PATH)

    print(f"cv accuracy: {cv_acc:.3f} | train accuracy: {train_acc:.3f}")
    print("model saved in",MODEL_PATH)
