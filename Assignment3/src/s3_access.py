import os

import boto3
from dotenv import load_dotenv

### I load the .env file from the project root so the keys stay out of the code
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT,'.env'))

### the five variables needed to reach the S3 object
REQUIRED=['AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_DEFAULT_REGION','S3_BUCKET','S3_KEY']

def get_settings():
    ### checking that every variable exists before any call to AWS
    missing=[k for k in REQUIRED if not os.getenv(k)]
    if missing:
        raise RuntimeError('missing variables: '+', '.join(missing))
    return {k:os.getenv(k) for k in REQUIRED}

def get_client(cfg):
    ### the client uses the keys from the .env file and the region of the bucket
    return boto3.client('s3',aws_access_key_id=cfg['AWS_ACCESS_KEY_ID'],aws_secret_access_key=cfg['AWS_SECRET_ACCESS_KEY'],region_name=cfg['AWS_DEFAULT_REGION'])

def head(cfg):
    ### head_object reads only the metadata, so the CSV is not downloaded
    return get_client(cfg).head_object(Bucket=cfg['S3_BUCKET'],Key=cfg['S3_KEY'])

if __name__=='__main__':
    cfg=get_settings()
    meta=head(cfg)
    print('bucket:',cfg['S3_BUCKET'])
    print('key:',cfg['S3_KEY'])
    print('size in bytes:',meta['ContentLength'])
    print('last modified:',meta['LastModified'])
    print('content type:',meta.get('ContentType'))
