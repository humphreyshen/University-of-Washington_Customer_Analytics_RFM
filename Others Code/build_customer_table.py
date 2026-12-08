"""
Build one-row-per-customer table from the three DMEF files.

Input files (put them in the same folder as this script, or change DATA_DIR):
    1_DMEF_order_return_detail.txt   order lines
    2_DMEF_offer_xref.txt            offers with drop dates
    3_DMEF_mailfile.txt              catalog contacts

Output:
    customer_table.csv   one row per customer who bought before the cutoff,
                         with predictors (from before the cutoff) and the
                         target "buyer" (ordered in the 12 months after it)
    clean_orders.csv     cleaned order-level data (one row per order), handy
                         for summary charts and rfm_utils.getDataFrame

Run:  python build_customer_table.py
Needs: pandas, numpy
"""
import os
import numpy as np
import pandas as pd

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
CUTOFF = pd.Timestamp("2011-09-17")          # predictors use orders BEFORE this date
TARGET_END = CUTOFF + pd.DateOffset(years=1) # target window = 12 months after cutoff
MAIL_LOOKBACK = pd.DateOffset(years=1)       # count catalogs received in the year before cutoff


def path(name):
    return os.path.join(DATA_DIR, name)


# ---------------------------------------------------------------------------
# 1. Load and clean the order lines
# 1.a Drop exact duplicates
# 1.b Convert types, drop lines with missing order date
# 1.c Drop lines priced at $0 or less (free items, adjustments)
# 1.d Compute revenue actually kept = shipped share of the price, minus returns
# ---------------------------------------------------------------------------
lines = pd.read_csv(path("1_DMEF_order_return_detail.txt"), dtype=str)
print(f"Order lines loaded: {len(lines):,}")

# 1a. Exact duplicate rows
n = len(lines)
lines = lines.drop_duplicates() # Dropping Rules: only drop exact duplicates, not partial duplicates.
print(f"Dropped exact duplicate lines: {n - len(lines):,}")

# 1b. Types
num_cols = ["EXT_COST", "EXT_PRICE", "QUANTITY", "SHIP_QUANTITY",
            "CANCEL_QUANTITY", "RETN_QTY", "RETN_REVENUE"]
for c in num_cols:
    lines[c] = pd.to_numeric(lines[c], errors="coerce")
lines[["CANCEL_QUANTITY", "RETN_QTY", "RETN_REVENUE"]] = (
    lines[["CANCEL_QUANTITY", "RETN_QTY", "RETN_REVENUE"]].fillna(0))
lines["ORDER_DATE"] = pd.to_datetime(lines["ORDER_DATE"], format="%m/%d/%Y", errors="coerce")
lines = lines.dropna(subset=["ORDER_DATE"])

# 1c. Lines priced at $0 or less (free items, adjustments)
n = len(lines)
lines = lines[lines["EXT_PRICE"] > 0]
print(f"Dropped lines priced at $0 or less: {n - len(lines):,}")

# 1d. Revenue actually kept = shipped share of the price, minus 

# Ship share means the fraction of the order line that was actually shipped. If SHIP_QUANTITY is missing, assume it was fully shipped (1).
# Clip function ensures that the ship share is between 0 and 1, and fillna(1) fills any missing values with 1 (fully shipped).
ship_share = (lines["SHIP_QUANTITY"] / lines["QUANTITY"]).clip(0, 1).fillna(1) 

# Revenue are based on those orders has been shipped. 

# The gross revenue is calculated as the extended price multiplied by the ship share
lines["gross_rev"] = lines["EXT_PRICE"] * ship_share
# The cost is calculated similarly. 
lines["cost"] = lines["EXT_COST"] * ship_share
# The net revenue is then calculated as the gross revenue minus any return revenue, ensuring that it does not go below zero. 
lines["net_rev"] = (lines["gross_rev"] - lines["RETN_REVENUE"]).clip(lower=0)
# Finally, a cancelled flag is created to indicate whether any quantity was cancelled for that line.
lines["cancelled"] = (lines["CANCEL_QUANTITY"] > 0).astype(int)
print(f"Lines with a cancellation: {lines['cancelled'].sum():,}")

# ---------------------------------------------------------------------------
# 2. Roll lines up to orders
# ---------------------------------------------------------------------------
# Assuming orders columns are: CUSTNO, ORDER_NO, ORDER_DATE, ZIP, CHANNEL, gross_rev, net_rev, cost, RETN_REVENUE, QUANTITY, PRODUCT_CATEGORY_ID
# ---------------------------------------------------------------------------
orders = (lines.groupby(["CUSTNO", "ORDER_NO"])
          .agg(order_date=("ORDER_DATE", "min"),
               zip=("ZIP", "first"),
               channel=("CHANNEL", "first"),
               gross_rev=("gross_rev", "sum"),
               net_rev=("net_rev", "sum"),
               cost=("cost", "sum"),
               returned=("RETN_REVENUE", "sum"),
               n_items=("QUANTITY", "sum"),
               main_category=("PRODUCT_CATEGORY_ID",
                              lambda s: s.value_counts().index[0]))
          .reset_index())
# Orders where everything was cancelled/returned still count as a purchase attempt;
# drop ones with no shipped revenue at all
orders = orders[orders["gross_rev"] > 0]
print(f"Orders after cleaning: {len(orders):,}  Customers: {orders['CUSTNO'].nunique():,}")

# ---------------------------------------------------------------------------
# 3. Split at the cutoff
# ---------------------------------------------------------------------------
pre = orders[orders["order_date"] < CUTOFF]
post = orders[(orders["order_date"] >= CUTOFF) & (orders["order_date"] < TARGET_END)]
pre_lines = lines[lines["ORDER_DATE"] < CUTOFF]

# ---------------------------------------------------------------------------
# 4. Customer predictors (only from pre-cutoff data)
# ---------------------------------------------------------------------------
g = pre.groupby("CUSTNO")  #groupby object for pre-cutoff orders, used to compute customer-level features
cust = pd.DataFrame({
    "zip": g["zip"].first(), #Choose the first zip code associated with the customer
    "recency_days": (CUTOFF - g["order_date"].max()).dt.days, #Recency is the number of days since the customer's last order before the cutoff date
    "tenure_days": (CUTOFF - g["order_date"].min()).dt.days, #Tenure is the number of days since the customer's first order before the cutoff date
    "frequency": g["ORDER_NO"].nunique(), #Frequency is the number of unique orders placed by the customer before the cutoff date
    "monetary_total": g["net_rev"].sum().round(2), #Monetary total is the total net revenue generated by the customer before the cutoff date, rounded to two decimal places
    "gross_total": g["gross_rev"].sum().round(2), #Gross total is the total gross revenue generated by the customer before the cutoff date, rounded to two decimal places
    "margin_total": (g["net_rev"].sum() - g["cost"].sum()).round(2), #Margin total is the total margin generated by the customer before the cutoff date, rounded to two decimal places
    "returned_total": g["returned"].sum().round(2), #Returned total is the total amount of revenue returned by the customer before the cutoff date, rounded to two decimal places
    "orders_last_12m": pre[pre["order_date"] >= CUTOFF - pd.DateOffset(years=1)]
                       .groupby("CUSTNO")["ORDER_NO"].nunique(), #Number of unique orders placed by the customer in the 12 months before the cutoff date
})
cust["orders_last_12m"] = cust["orders_last_12m"].fillna(0).astype(int)
cust["avg_order_value"] = (cust["monetary_total"] / cust["frequency"]).round(2)
cust["return_rate"] = (cust["returned_total"] / cust["gross_total"]).clip(0, 1).round(4)

# Channel mix (share of orders by web / phone / mail)
ch = pd.crosstab(pre["CUSTNO"], pre["channel"], normalize="index") #crosstab is to compute the proportion of orders by channel for each customer
for code, name in [("WE", "share_web"), ("PH", "share_phone"), ("ML", "share_mail")]: #WE = Web, PH = Phone, ML = Mail
    cust[name] = ch[code].round(3) if code in ch else 0.0
cust[["share_web", "share_phone", "share_mail"]] = cust[["share_web", "share_phone", "share_mail"]].fillna(0)
cust["first_channel"] = pre.sort_values("order_date").groupby("CUSTNO")["channel"].first()
# First channel is the first channel used by the customer to place an order before the cutoff date.

# Product categories
cat_spend = pre_lines.groupby(["CUSTNO", "PRODUCT_CATEGORY_ID"])["net_rev"].sum()
cust["main_category"] = cat_spend.groupby(level=0).idxmax().str[1]
cust["n_categories"] = pre_lines.groupby("CUSTNO")["PRODUCT_CATEGORY_ID"].nunique()

# ---------------------------------------------------------------------------
# 5. Mail file: catalogs received in the year before the cutoff + gender
# ---------------------------------------------------------------------------
offers = pd.read_csv(path("2_DMEF_offer_xref.txt"), dtype=str)
offers["drop_date"] = pd.to_datetime(offers["ACTUAL_DROP_DATE"], format="%m/%d/%Y", errors="coerce")

mail = pd.read_csv(path("3_DMEF_mailfile.txt"), dtype=str)
mail.columns = [c.strip().lower() for c in mail.columns]   # cust_no, offer_id, zip, out_gender
mail = mail.drop_duplicates()
mail = mail.merge(offers[["OFFER_ID", "drop_date"]], left_on="offer_id",
                  right_on="OFFER_ID", how="left")
recent_mail = mail[(mail["drop_date"] < CUTOFF) &
                   (mail["drop_date"] >= CUTOFF - MAIL_LOOKBACK)]
cust["catalogs_last_12m"] = recent_mail.groupby("cust_no").size()
cust["catalogs_last_12m"] = cust["catalogs_last_12m"].fillna(0).astype(int)
cust["catalogs_total_pre"] = mail[mail["drop_date"] < CUTOFF].groupby("cust_no").size()
cust["catalogs_total_pre"] = cust["catalogs_total_pre"].fillna(0).astype(int)

gender = (mail.assign(out_gender=mail["out_gender"].str.strip().replace("", np.nan))
          .dropna(subset=["out_gender"])
          .groupby("cust_no")["out_gender"].agg(lambda s: s.value_counts().index[0]))
cust["gender"] = gender
cust["gender"] = cust["gender"].fillna("U")
cust["in_mail_file"] = cust.index.isin(mail["cust_no"]).astype(int)

# ---------------------------------------------------------------------------
# 6. Target: bought in the 12 months after the cutoff
# ---------------------------------------------------------------------------
pg = post.groupby("CUSTNO")
cust["buyer"] = cust.index.isin(post["CUSTNO"]).astype(int)
cust["future_revenue"] = pg["net_rev"].sum().reindex(cust.index).fillna(0).round(2)
cust["future_margin"] = (pg["net_rev"].sum() - pg["cost"].sum()).reindex(cust.index).fillna(0).round(2)

# ---------------------------------------------------------------------------
# 7. Save
# ---------------------------------------------------------------------------
cust.index.name = "custno"
cust = cust.reset_index()
cust.to_csv(path("customer_table.csv"), index=False)
orders.to_csv(path("clean_orders.csv"), index=False)

print(f"\nCustomer table: {len(cust):,} customers, {cust.shape[1]} columns")
print(f"Buy rate in the 12 months after {CUTOFF.date()}: {cust['buyer'].mean():.2%}")
print("Saved customer_table.csv and clean_orders.csv")
