import os
import sys
import json
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

### paths from the project folder
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAIN=os.path.join(BASE,"data","train.csv")
NEW=os.getenv("NEW_DATA",os.path.join(BASE,"data","test.csv"))
REPORTS=os.path.join(BASE,"reports")

### a feature has drift when the ks test p value is lower than this
P_VALUE=0.05

### reference data (train) and new data
ref=pd.read_csv(TRAIN).drop(columns=["target"])
new=pd.read_csv(NEW).drop(columns=["target"],errors="ignore")

### with --simulate we move the new data to see that the check works
if "--simulate" in sys.argv:
    rng=np.random.default_rng(0)
    new=new*1.3+rng.normal(0,0.3,new.shape)
    print("simulated drift: values x1.3 plus noise")

### ks test for each feature
results={}
for col in ref.columns:
    stat,p=ks_2samp(ref[col],new[col])
    results[col]={"ks_stat":round(float(stat),3),"p_value":round(float(p),4),"drift":bool(p<P_VALUE)}
    print(f"{col:<14} ks={stat:.3f}  p={p:.4f}  {'DRIFT' if p<P_VALUE else 'ok'}")

### save the report
drifted=[c for c,r in results.items() if r["drift"]]
os.makedirs(REPORTS,exist_ok=True)
with open(os.path.join(REPORTS,"drift.json"),"w") as f:
    json.dump({"features":results,"drifted":drifted},f,indent=2)

### fail when more than half of the features have drift
if len(drifted)>len(ref.columns)/2:
    print(f"FAILED: drift in {len(drifted)} of {len(ref.columns)} features {drifted}")
    sys.exit(1)
print(f"drift check passed ({len(drifted)} of {len(ref.columns)} features with drift)")
