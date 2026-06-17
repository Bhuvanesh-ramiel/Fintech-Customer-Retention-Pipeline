import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
num_customers = 5000
num_transactions = 27500  # Generates well over the 25K+ target

print("🚀 Starting Fintech Pipeline Data Simulation...")

# -------------------------------------------------------------
# 1. GENERATE CUSTOMER PROFILES DATA
# -------------------------------------------------------------
customer_ids = [f"CUST_{i:04d}" for i in range(1, num_customers + 1)]

# Create sign-up dates spread across a 1-year timeline
base_date = datetime(2025, 1, 1)
signup_dates = [base_date + timedelta(days=int(np.random.randint(0, 365))) for _ in range(num_customers)]
account_types = np.random.choice(['Standard', 'Premium', 'VIP'], size=num_customers, p=[0.70, 0.25, 0.05])

# Generate credit scores following a natural distribution
credit_scores = np.random.normal(loc=680, scale=70, size=num_customers).astype(int)
credit_scores = np.clip(credit_scores, 500, 850) # Keep within legal credit limits

# Systemic Churn Logic: Lower credit scores + Standard accounts drive a higher probability of account closure
is_churned = []
for i in range(num_customers):
    if account_types[i] == 'Standard' and credit_scores[i] < 600:
        p_churn = 0.65
    elif account_types[i] == 'VIP':
        p_churn = 0.04
    else:
        p_churn = 0.15
    is_churned.append(np.random.choice([1, 0], p=[p_churn, 1 - p_churn]))

# Inject Systemic Missing Values: Introduce NaN fields in credit scores to simulate new/unscored users
credit_scores_with_nan = [np.nan if np.random.rand() < 0.08 else score for score in credit_scores]

raw_customers = pd.DataFrame({
    'customer_id': customer_ids,
    'signup_date': signup_dates,
    'account_type': account_types,
    'credit_score': credit_scores_with_nan,
    'is_churned': is_churned
})

# -------------------------------------------------------------
# 2. GENERATE TRANSACTION LOGS DATA
# -------------------------------------------------------------
tx_ids = [f"TX_{i:06d}" for i in range(1, num_transactions + 1)]
tx_cust_ids = np.random.choice(customer_ids, size=num_transactions)

# Exponential distribution to mimic real spending behavior (lots of small transactions, few massive ones)
tx_amounts = np.round(np.random.exponential(scale=65, size=num_transactions) + 1.50, 2)
merchant_categories = np.random.choice(['Groceries', 'Retail', 'Entertainment', 'Crypto', 'Gambling', 'Utilities'], 
                                       size=num_transactions, p=[0.35, 0.25, 0.20, 0.05, 0.05, 0.10])
locations = np.random.choice(['Chennai', 'Mumbai', 'Bangalore', 'Delhi', 'International'], 
                             size=num_transactions, p=[0.40, 0.25, 0.15, 0.15, 0.05])

# Systemic Fraud Logic: Crypto/Gambling + International terminal location flags an aggressive fraud probability
is_fraudulent = []
for i in range(num_transactions):
    if merchant_categories[i] in ['Crypto', 'Gambling'] and locations[i] == 'International':
        p_fraud = 0.80
    elif tx_amounts[i] > 1500:
        p_fraud = 0.50
    else:
        p_fraud = 0.01  # Baseline organic transaction noise
    is_fraudulent.append(np.random.choice([1, 0], p=[p_fraud, 1 - p_fraud]))

raw_transactions = pd.DataFrame({
    'transaction_id': tx_ids,
    'customer_id': tx_cust_ids,
    'amount': tx_amounts,
    'merchant_category': merchant_categories,
    'location': locations,
    'is_fraudulent': is_fraudulent
})

# -------------------------------------------------------------
# 3. EXPORT RAW ASSETS TO SIMULATE AN INGESTION DIRECTORY
# -------------------------------------------------------------
os.makedirs('./fintech_raw_data', exist_ok=True)
raw_customers.to_csv('./fintech_raw_data/raw_user_profiles.csv', index=False)
raw_transactions.to_csv('./fintech_raw_data/raw_transaction_logs.csv', index=False)

print(f"📦 INGESTION LAYER VERIFIED!")
print(f" -> Exported user profiles matrix: {raw_customers.shape}")
print(f" -> Exported transaction logs matrix: {raw_transactions.shape}\n")
print("Ready for Phase 2: Data Engineering & Transformation Pipeline.")