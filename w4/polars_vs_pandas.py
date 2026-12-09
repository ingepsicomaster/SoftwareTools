import time
import pandas as pd
import polars as pl

### nyc taxi data, the file comes from the case study download
FILE="yellow_tripdata_2021-01.csv.gz"

### pandas: read 100k rows and get the average fare for trips with more than 2 passengers
start=time.time()
df_pd=pd.read_csv(FILE,nrows=100000,low_memory=False)
result_pd=df_pd[df_pd['passenger_count']>2]['total_amount'].mean()
end=time.time()
print("Pandas result:",round(result_pd,4))
print("Pandas execution time:",round(end-start,3),"seconds")

### polars: same work
start=time.time()
df_pl=pl.read_csv(FILE,n_rows=100000,infer_schema_length=10000)
result_pl=df_pl.filter(pl.col('passenger_count')>2).select(pl.col('total_amount').mean()).item()
end=time.time()
print("Polars result:",round(result_pl,4))
print("Polars execution time:",round(end-start,3),"seconds")
