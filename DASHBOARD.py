
import os
import pandas as pd
import matplotlib.pyplot as plt

# Read Hadoop MapReduce output
records = []

with open("mapreduce_output.txt", "r") as file:
    for line in file:
        try:
            key, value = line.strip().split("\t")
            category, name = key.split("|", 1)

            records.append({
                "type": category,
                "name": name,
                "value": int(value)
            })
        except ValueError:
            continue

df = pd.DataFrame(records)

# Create reports folder
os.makedirs("reports", exist_ok=True)

def get_data(record_type):
    return df[df["type"] == record_type].copy()

# 1. Store revenue
stores = get_data("STORE").sort_values(
    "value", ascending=False
)

stores.head(10).to_csv(
    "reports/top_stores.csv", index=False
)

stores.tail(10).sort_values(
    "value"
).to_csv("reports/bottom_stores.csv", index=False)

# 2. Product analysis
products = get_data("PRODUCT").rename(
    columns={"value": "quantity"}
)

product_revenue = get_data("PRODUCT_REVENUE").rename(
    columns={"value": "revenue"}
)

top_products = products.merge(
    product_revenue[["name", "revenue"]],
    on="name"
).sort_values("revenue", ascending=False)

top_products.head(10).to_csv(
    "reports/top_products.csv", index=False
)

# 3. Category revenue
categories = get_data("CATEGORY")

# 4. Daily sales
daily = get_data("DAY").rename(
    columns={"name": "date", "value": "revenue"}
).sort_values("date")

daily.to_csv("reports/daily_sales.csv", index=False)

# 5. Sales decline alerts
daily["previous_revenue"] = daily["revenue"].shift(1)

daily["decline_percent"] = (
    (daily["previous_revenue"] - daily["revenue"])
    / daily["previous_revenue"] * 100
)

alerts = daily[
    daily["decline_percent"] > 10
].copy()

alerts.to_csv("reports/sales_alerts.csv", index=False)

# Create graphs
os.makedirs("graphs", exist_ok=True)

# Graph 1: Store revenue
plt.figure(figsize=(10, 5))
plt.bar(stores.head(10)["name"], stores.head(10)["value"])
plt.title("Top 10 Stores by Revenue")
plt.xlabel("Store")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("graphs/store_revenue.png")
plt.close()

# Graph 2: Top products
plt.figure(figsize=(10, 5))
plt.bar(top_products.head(10)["name"],
        top_products.head(10)["revenue"])
plt.title("Top 10 Products by Revenue")
plt.xlabel("Product")
plt.ylabel("Revenue")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("graphs/top_products.png")
plt.close()

# Graph 3: Category revenue
plt.figure(figsize=(9, 5))
plt.bar(categories["name"], categories["value"])
plt.title("Category-wise Revenue")
plt.xlabel("Category")
plt.ylabel("Revenue")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("graphs/category_revenue.png")
plt.close()

# Graph 4: Hourly sales
hourly = get_data("HOUR")
hourly["name"] = hourly["name"].astype(int)
hourly = hourly.sort_values("name")

plt.figure(figsize=(10, 5))
plt.plot(hourly["name"], hourly["value"], marker="o")
plt.title("Hourly Sales Performance")
plt.xlabel("Hour")
plt.ylabel("Revenue")
plt.xticks(range(24))
plt.grid(True)
plt.tight_layout()
plt.savefig("graphs/hourly_sales.png")
plt.close()

# Graph 5: Daily sales
plt.figure(figsize=(10, 5))
plt.plot(daily["date"], daily["revenue"], marker="o")
plt.title("Daily Sales Performance")
plt.xlabel("Date")
plt.ylabel("Revenue")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("graphs/daily_sales.png")
plt.close()

print("================================")
print("RETAIL ANALYTICS COMPLETED")
print("================================")
print("CSV reports generated: 5")
print("Graphs generated: 5")
print("Sales decline alerts:", len(alerts))
print("Total revenue:",
      get_data("TOTAL").query(
          "name == 'Revenue'"
      )["value"].sum())
print("================================")
