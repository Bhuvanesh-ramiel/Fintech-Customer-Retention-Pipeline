import os
import pandas as pd
import numpy as np

print("⚙️ Initializing Fintech Transformation Pipeline...")

# 1. LOAD RAW DATASETS
raw_cust_path = "./fintech_raw_data/raw_user_profiles.csv"
raw_tx_path = "./fintech_raw_data/raw_transaction_logs.csv"

if not os.path.exists(raw_cust_path) or not os.path.exists(raw_tx_path):
    print("❌ Error: Raw files not found! Make sure you ran generate_data.py first.")
    exit()

cust_df = pd.read_csv(raw_cust_path)
tx_df = pd.read_csv(raw_tx_path)

# -------------------------------------------------------------
# 2. DATA CLEANING: STATISTICAL IMPUTATION
# -------------------------------------------------------------
# Find the overall median credit score of existing users
median_credit_score = cust_df['credit_score'].median()

# Fill the missing (NaN) values with the median to ensure stable distribution
cust_df['credit_score'] = cust_df['credit_score'].fillna(median_credit_score)
print(f" -> Imputed missing credit scores using database median: {int(median_credit_score)}")

# -------------------------------------------------------------
# 3. FEATURE ENGINEERING: COMPUTE USER-LEVEL AGGREGATIONS
# -------------------------------------------------------------
# We need to calculate total spending (Monetary) and transaction volume (Frequency) per user
user_metrics = tx_df.groupby('customer_id').agg(
    total_spend=('amount', 'sum'),
    transaction_count=('transaction_id', 'count'),
    total_fraud_incidents=('is_fraudulent', 'sum')
).reset_index()

# Merge metrics back into our master customer table
processed_customers = pd.merge(cust_df, user_metrics, on='customer_id', how='left')

# If a customer made zero transactions, fill their NaN metrics with 0
processed_customers['total_spend'] = processed_customers['total_spend'].fillna(0)
processed_customers['transaction_count'] = processed_customers['transaction_count'].fillna(0)
processed_customers['total_fraud_incidents'] = processed_customers['total_fraud_incidents'].fillna(0)

# -------------------------------------------------------------
# 4. RFM LOGIC: RECENCY, FREQUENCY, MONETARY SEGMENTATION
# -------------------------------------------------------------
# Let's create an operational tier metric based on spending behavior
# High frequency/spend = High Value Customer, Low frequency/spend = At-Risk User
conditions = [
    (processed_customers['total_spend'] >= 500) & (processed_customers['transaction_count'] >= 10),
    (processed_customers['total_spend'] > 0) & (processed_customers['total_spend'] < 500),
    (processed_customers['total_spend'] == 0)
]
segments = ['High-Value Core', 'Standard Active', 'Dormant Account']

processed_customers['customer_segment'] = np.select(conditions, segments, default='Standard Active')

# -------------------------------------------------------------
# 5. EXPORT PRODUCTION-READY DATA ASSETS
# -------------------------------------------------------------
# Save out separate processed files that clean dashboards can query instantly
processed_customers.to_csv('./fintech_raw_data/processed_customer_insights.csv', index=False)
tx_df.to_csv('./fintech_raw_data/processed_transaction_analytics.csv', index=False)

print("📊 PIPELINE EXPORT SUCCESSFUL!")
print(f" -> Saved 'processed_customer_insights.csv' {processed_customers.shape}")
print(f" -> Saved 'processed_transaction_analytics.csv' {tx_df.shape}")
print("\nNext Up Phase 3: Loading Into Power BI!")