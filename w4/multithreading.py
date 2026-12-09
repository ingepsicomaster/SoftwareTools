import math
import time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor

### nyc taxi data, the file comes from the case study download
FILE="yellow_tripdata_2021-01.csv.gz"

### only the first 100k rows for the demo
df=pd.read_csv(FILE,nrows=100000,low_memory=False)


### slow operation for each row
def expensive_operation(row):
    return math.sqrt(row['trip_distance']**2+row['total_amount']**2)


### one thread
start=time.time()
results_single=df.apply(expensive_operation,axis=1)
end=time.time()
print("Single-threaded execution time:",round(end-start,2),"seconds")

### split the table in chunks, one chunk for each thread
n_chunks=5
size=len(df)//n_chunks
chunks=[df.iloc[i:i+size] for i in range(0,len(df),size)]


def process_chunk(chunk):
    return chunk.apply(expensive_operation,axis=1)


### many threads with ThreadPoolExecutor
start=time.time()
with ThreadPoolExecutor(max_workers=n_chunks) as executor:
    results_chunks=list(executor.map(process_chunk,chunks))
results_parallel=pd.concat(results_chunks)
end=time.time()
print("Multithreaded execution time:",round(end-start,2),"seconds")

### both ways give the same numbers
print("Same results:",results_single.equals(results_parallel))
### note: the gil lets only one thread run python code at the same time,
### so threads do not help much with this kind of work
