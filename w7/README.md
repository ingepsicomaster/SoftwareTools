# Class Activity: Mini ML Workflow on AWS

Goal: use S3 for the data and the model, and train a random forest in the cloud.

## What I did

| Step | Status | How |
|---|---|---|
| 1. Launch EC2 instance | not possible | my IAM user has no EC2 permissions (`UnauthorizedOperation`, see `aws_activity_log.txt`) |
| 2. Upload data to S3 | done | `iris.csv` uploaded to my course bucket in the folder `w7/` |
| 3. Install dependencies | done locally | pandas, scikit-learn, boto3, joblib, python-dotenv |
| 4. Train and store model | done | `train_model.py` reads `iris.csv` from S3, trains, and uploads `rf_model.pkl` to S3 |
| 5. Verify and clean up | done | `aws s3 ls` shows both files; I downloaded the model again and it predicts correctly |

Because EC2 was blocked, I ran the same script on my laptop. The script does not change: it only needs AWS credentials and access to the bucket, so it works the same on EC2.

## Files

- `iris.csv`: iris data with a header, made from `iris (1).zip` (150 rows, 3 classes)
- `train_model.py`: reads the data from S3, trains the model (test accuracy 0.9), uploads `rf_model.pkl`
- `aws_activity_log.txt`: commands and outputs of every step
- `screenshots/s3_train_and_upload.png`: terminal with the upload, the training and the files in S3
- `.env` (not in git): `BUCKET` and `PREFIX=w7/`

## Run it

```
pip install pandas scikit-learn boto3 joblib python-dotenv
aws s3 cp iris.csv s3://<bucket>/w7/iris.csv
python train_model.py
aws s3 ls s3://<bucket>/w7/
```

## When the EC2 permissions are added

These are the commands for steps 1 and 3 with the CLI (Ubuntu 22.04, t3.micro, ssh only from my ip):

```
aws ec2 create-key-pair --key-name mlops-key --query KeyMaterial --output text > mlops-key.pem
aws ec2 create-security-group --group-name mlops-ssh --description "ssh for the ml activity"
aws ec2 authorize-security-group-ingress --group-name mlops-ssh --protocol tcp --port 22 --cidr <my-ip>/32
aws ec2 run-instances --image-id <ubuntu-22.04-ami> --instance-type t3.micro --key-name mlops-key --security-groups mlops-ssh
ssh -i mlops-key.pem ubuntu@<public-dns>
sudo apt update && sudo apt install python3-pip -y
pip install pandas scikit-learn boto3 joblib python-dotenv
python3 train_model.py
aws ec2 terminate-instances --instance-ids <instance-id>
```

The instance also needs access to S3, the best way is an IAM role (instance profile) with read and write on the bucket, not access keys copied to the machine.
