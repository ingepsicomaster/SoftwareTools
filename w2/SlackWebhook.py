### how to make the slack webhook:
### go to the slack workspace and install the incoming webhooks app
### create a new webhook for the #mlalerts channel
### copy the url and save it in the .env file as SLACK_URL

import os
import time
import requests
from dotenv import load_dotenv

### read the webhook url from the .env file
load_dotenv()
WEBHOOK_URL=os.getenv('SLACK_URL')

if not WEBHOOK_URL:
    raise SystemExit("SLACK_URL is missing in the .env file")


### send one message to the channel
def send_slack_message(message):
    payload={"text":message}
    r=requests.post(WEBHOOK_URL,json=payload,timeout=10)
    if r.status_code!=200:
        print("slack error:",r.status_code,r.text)
    return r.status_code


### fake training, one alert for each epoch
for epoch in range(1,6):
    accuracy=0.7+epoch*0.05
    msg=f"Training Update - Epoch {epoch}: Accuracy = {accuracy:.2f}"
    print(msg,"| status:",send_slack_message(msg))
    time.sleep(2)

### last message when the training is done
print("Training Completed | status:",send_slack_message("Training Completed!"))
