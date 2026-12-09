# Classroom Activity: Data Pipeline for an Online Electronics Store

## The problem

The store needs one data pipeline for three things:

1. Daily sales reports for finance and operations
2. Real-time inventory updates for the website
3. Personalized product recommendations for customers

## My design

```mermaid
flowchart LR
    subgraph Sources
        A[Web and app orders]
        B[Warehouse stock system]
        C[Clickstream: views, carts, searches]
        D[Product catalog and customers DB]
    end

    A --> K[(Event stream<br/>Kafka / Kinesis)]
    B --> K
    C --> K
    D -- daily CDC export --> L

    K --> S[Stream processing<br/>Flink / Spark Streaming]
    S --> R[(Inventory cache<br/>Redis)]
    R --> W[Website stock badge]

    K -- raw events --> L[(Data lake raw zone<br/>S3, partitioned by date)]
    L --> E[Nightly batch ETL<br/>Spark + Airflow]
    E --> DW[(Warehouse clean zone<br/>Snowflake / BigQuery)]
    DW --> BI[Daily sales dashboards]

    DW --> F[(Feature store)]
    S -- recent clicks --> F
    F --> M[Recommendation model<br/>retrained weekly]
    M --> API[Recommendation API]
    API --> W
```

## 1. Which flows need near real time

**Inventory** must be near real time. If a customer buys the last TV, the website must show "out of stock" in a few seconds, or we sell products we do not have. Every order, return and warehouse movement is sent as an event to a stream (Kafka or Kinesis). A small stream job keeps the stock number for each product and writes it into a fast cache (Redis) that the website reads.

The **recent clicks** of a customer are also streamed, so the recommendations can change during the same visit (for example, show cables after the customer looks at a monitor).

## 2. Which flows are fine with batch

**Daily sales reports** are fine with batch. Finance needs correct and complete numbers, not numbers from one second ago. A nightly job (Spark, scheduled with Airflow) runs after midnight, reads the whole day, removes duplicates, joins products and customers, and builds the sales tables. The report is ready before the team starts work.

**Training the recommendation model** is also batch, for example once a week, because it needs a lot of history and takes time.

## 3. Where raw data should be kept

All raw data goes into a **data lake** (for example S3) in a raw zone, exactly as it arrived, in folders by date (`raw/orders/date=2026-12-09/`). We never change these files. This is cheap storage and it lets us:

- run the batch jobs again if we find a bug
- train new models with old data
- check what really happened for an audit

## 4. Where structured, cleaned data belongs

The cleaned data goes into a **data warehouse** (Snowflake, BigQuery or Redshift) in a clean zone. Here the tables have a fixed schema, no duplicates, correct types and clear names, for example `fact_sales`, `dim_product`, `dim_customer` and `dim_date`. The finance dashboards and analysts only read from here. Personal data like emails and phone numbers is masked before it gets here (same idea as the PII step in the ETL lab).

## 5. How to mix batch and streaming

The same events feed both paths:

- the **stream path** gives a fast answer (stock now)
- the **batch path** gives the correct answer (sales of yesterday)

The stream job writes every event to the data lake too, so the nightly batch uses the same data. Each night the batch result is compared with the stream counts: if the stock in Redis is different from the stock in the warehouse, we fix the cache and send an alert. This is like the lambda architecture: speed layer plus batch layer.

## 6. How AI models use historical and incremental data

- **Historical data:** the model is trained every week with months of orders and clicks from the warehouse and the data lake. The features (for example "how many times the customer bought audio products") are saved in a **feature store**.
- **Incremental data:** every night only the new rows are added, using a watermark on `updated_at`, like the incremental load in the ETL lab. The stream also updates a few live features, like "products seen in the last 30 minutes".
- When the website asks for recommendations, the API reads the trained model plus the newest features, so the answer uses the long history and what the customer is doing right now.

## 7. Quality and monitoring

- Every job writes a run log (rows in, rows loaded, rows rejected, time), like the `pipeline_runs` table in the lab.
- Bad rows go to a quarantine table, they are not deleted.
- Alerts in Slack when a job fails or when the numbers look strange (for example sales are 50% lower than last week).
- The model is checked for data drift and its accuracy is tracked with MLflow.

## Summary table

| Need | Speed | Path | Storage |
|---|---|---|---|
| Daily sales reports | Once a day | Batch (Spark + Airflow) | Warehouse, clean zone |
| Inventory on the website | Seconds | Streaming (Kafka + Flink) | Redis cache |
| Recommendations | Training weekly, serving live | Batch training + stream features | Feature store + model API |
| Raw copy of everything | | Written by both paths | Data lake, raw zone |
