# Time Window Design: Cutoff, Target Window, and Mail Lookback

This note explains why `build_customer_table.ipynb` splits the data by time, using these three settings:

```python
CUTOFF = pd.Timestamp("2011-09-17")           # predictors use orders BEFORE this date
TARGET_END = CUTOFF + pd.DateOffset(years=1)  # target window = 12 months after cutoff
MAIL_LOOKBACK = pd.DateOffset(years=1)        # count catalogs received in the year before cutoff
```

---

## 1. Core idea: stand at a past date and predict the future

Our business question is: **which customers will buy again?** If we can answer it, the company can decide who should get the next catalog.

We only have historical data, so we have no real "future" to test against. Instead, we pick a date in the past and pretend that it is "today":

```
2004-12-16 ──────────────────── 2011-09-17 ─────────────── 2012-09-17
      PAST: build predictors       │      FUTURE: build target
      (RFM, channel, category,     │      (buyer = did they order?)
       catalogs received, ...)     │
                                 CUTOFF                    TARGET_END
```

- **Before the cutoff:** we use only this data to build each customer's features. Examples are recency, frequency, monetary value, channel mix, product categories and catalogs received.
- **12 months after the cutoff:** we only check whether the customer bought anything. This becomes the answer the model learns to predict (`buyer`, plus `future_revenue` and `future_margin`).

The model therefore learns: *"Given what we knew about a customer at that point, will they buy in the next year?"* That is the same situation the company faces in real life. It knows only the past and has to predict next year.

---

## 2. Why not mix past and future? (Data leakage)

Suppose predictors included orders placed after the cutoff. A customer who bought in 2012 would then have a higher `frequency`, and the model would learn that "high frequency → buyer." Accuracy would look great, but only because the model had **seen the answer**. In real use, future orders are not available, so the model would fail.

The cutoff guarantees:

| | Data used | Time period |
|---|---|---|
| **Predictors (X)** | orders, catalogs, customer info | strictly **before** `CUTOFF` |
| **Target (y)** | did the customer order? how much? | `CUTOFF` ≤ date < `TARGET_END` |

---

## 3. Why these specific values?

### `CUTOFF = 2011-09-17`

Order dates in the cleaned data run from **2004-12-16 to 2012-09-17**. The cutoff is the **last date in the data minus one year**. This choice:

- leaves a full 12-month window after the cutoff to observe purchases, and
- gives every customer the **same observation period**, so the target is comparable across customers.

### `TARGET_END = CUTOFF + 1 year`

We predict purchases in the **next 12 months** for these reasons:

- **Seasonality:** a full year covers every season, including the holiday shopping peak. A shorter window could be biased by timing.
- **Business planning:** catalog and direct-marketing budgets are usually planned yearly, so "will this customer buy next year?" is easy to act on.
- **Enough positives:** with a shorter window, even fewer customers would count as buyers. The buy rate is already only about **4.8%**, so the classes are very imbalanced.

### `MAIL_LOOKBACK = 1 year`

`catalogs_last_12m` counts only the catalogs a customer received in the **year before the cutoff**:

- **Recency matters:** a catalog mailed last year says more about how actively the company is targeting a customer than one mailed five years ago.
- **Consistency:** it matches the window of `orders_last_12m`, so the "recent activity" features share the same time frame.
- **No leakage:** it also stops at the cutoff, so catalogs mailed in the future are never counted.

We also keep `catalogs_total_pre` (all catalogs received before the cutoff) to capture long-term contact history alongside the recent count.

---

## 4. One-sentence summary

> We stand on **2011-09-17**, use only information known on that date (including catalogs received in the previous year), and predict whether each customer will buy in the **following 12 months**. Because the data ends on **2012-09-17**, we can check how good those predictions are.
