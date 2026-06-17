import pandas as pd
import sqlite3

print("🔌 Connecting to local SQL database...")

# 1. Load our engineered CSV file
df = pd.read_csv("./fintech_raw_data/processed_customer_insights.csv")

# 2. Establish a connection to an in-memory SQL database
conn = sqlite3.connect("fintech_bank.db")

# 3. Push the data into a real SQL table named 'customers'
df.to_sql("customers", conn, if_exists="replace", index=False)
print("💾 Table 'customers' successfully created in fintech_bank.db!")

# 4. WRITE A SELECT QUERY
query = "SELECT customer_id, credit_score, customer_segment FROM customers WHERE customer_segment = 'High-Value Core' LIMIT 5;"
result = pd.read_sql_query(query, conn)

print("\n🔍 Executing SQL Query: Top 5 High Value Customers:")
print(result)

conn.close()