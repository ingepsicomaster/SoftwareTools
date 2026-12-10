# Class Activity: Mini ML Workflow on AWS

Goal: use S3 for the data and the model, and train a random forest on an EC2 instance.

## What I did

| Step | How |
|---|---|
| 1. Launch EC2 instance | `mlops-w7`, Ubuntu 24.04 LTS, t3.micro (free tier), ca-central-1, SSH allowed. I used EC2 Instance Connect from the browser, so I did not need a key pair |
| 2. Upload data to S3 | `iris.csv` in my course bucket, folder `w7/` |
| 3. Install dependencies on EC2 | `python3-venv`, then pandas, scikit-learn, boto3, joblib and python-dotenv inside a venv |
| 4. Train and store model | `train_model.py` reads `iris.csv` from S3, trains the random forest (test accuracy 0.9) and uploads `rf_model.pkl` to S3 |
| 5. Verify and clean up | the bucket shows `w7/rf_model.pkl`, the instance is terminated and the IAM role is deleted |

To give the instance access to S3 I made an IAM role (`ec2-s3-w7-role`) and attached it to the instance as instance profile. This way no access keys are copied to the machine.

The AMI from the class (Ubuntu 22.04) was only offered with SQL Server in the quick start, so I used Ubuntu 24.04. On 24.04 pip does not install packages in the system python, so I used a venv.

Before the EC2 run I also ran the same script on my laptop to test the S3 part.

## Files

- `iris.csv`: iris data with a header, made from `iris (1).zip` (150 rows, 3 classes)
- `train_model.py`: prints the host name, reads the data from S3, trains the model and uploads `rf_model.pkl`
- `aws_activity_log.txt`: commands and outputs of every step
- `.env` (not in git): `BUCKET` and `PREFIX=w7/`

## Screenshots

- `screenshots/ec2_instance_running.png`: the instance running in the EC2 console
- `screenshots/ec2_train_and_upload.png`: training on the instance (`running on: ip-172-31-4-179`) and the files in S3
- `screenshots/ec2_instance_terminated.png`: the instance terminated at the end
- `screenshots/s3_train_and_upload.png`: first test from my laptop

## Commands on the instance

```
sudo apt update && sudo apt install -y python3-pip python3-venv
python3 -m venv venv && source venv/bin/activate
pip install pandas scikit-learn boto3 joblib python-dotenv
python train_model.py
```
