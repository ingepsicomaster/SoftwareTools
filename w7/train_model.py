import io
import os
import socket
import boto3
import joblib
import pandas as pd
from dotenv import load_dotenv
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

### bucket and folder come from the .env file
load_dotenv()
bucket=os.getenv("BUCKET","mlops-lambton-bucket")
prefix=os.getenv("PREFIX","")
key=prefix+"iris.csv"
model_key=prefix+"rf_model.pkl"

### machine where the script runs
print("running on:",socket.gethostname())

### read the csv file from s3
s3=boto3.client('s3')
obj=s3.get_object(Bucket=bucket,Key=key)
df=pd.read_csv(io.BytesIO(obj['Body'].read()))
print("data from s3:",df.shape)

### last column is the label
X,y=df.iloc[:,:-1],df.iloc[:,-1]
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)

### train the random forest and check it
model=RandomForestClassifier(n_estimators=100,random_state=42).fit(X_train,y_train)
print("test accuracy:",round(accuracy_score(y_test,model.predict(X_test)),3))

### save the model and upload it back to s3
joblib.dump(model,"rf_model.pkl")
s3.upload_file("rf_model.pkl",bucket,model_key)
print("Model trained and uploaded to S3, key:",model_key)
