# University of Washington: Customer Analytics, RFM Analysis

BUS 513 Customer Analytics final project. The project asks **"Who will buy again?"** It builds RFM (Recency, Frequency, Monetary) scores from the DMEF Data Set 15 catalog-retailer data and evaluates them with gains and lift tables.

## Project structure

| Path | Contents |
|---|---|
| `main_RFM.ipynb` | Main analysis: RFM scoring, response rates by R/F/M cell, gains and lift tables |
| `utils/rfm_utils.py` | Course helper functions (`getIndependentScore`, etc.) |
| `Others Code/build_customer_table.py` / `.ipynb` | Builds `output/customer_table.csv` from the raw order and mail files |
| `Others Code/importDataSQL.ipynb` | Optional: loads the raw data into MySQL |
| `SQL/data_check.sql` | Data quality checks |
| `md/` | Notes: data set overview and time window design (cutoff 2011-09-17, 12-month target window) |
| `assets/` | Figures (data cleaning flowchart) |
| `data/` | DMEF Data Set 15 (raw data, zip) |
| `output/` | Generated tables (customer table, RFM scores, gains/lift) |
| `RFM_Example/` | Course RFM example (BBB data) |
| `doc/` | Assignment description and data set documentation |

## Getting started

1. **Restore the raw data.** `3_DMEF_mailfile.txt` (75 MB) is not committed because of GitHub's file size limits. Unzip the archive to restore it:
   ```bash
   unzip -n "data/DMEF DATA SET 15.zip" -d "data/DMEF DATA SET 15" -x "__MACOSX/*"
   ```
2. **Install packages:**
   ```bash
   pip install pandas numpy matplotlib seaborn jupyter
   ```
3. **(Optional) Rebuild the customer table:** run `Others Code/build_customer_table.py`. `output/customer_table.csv` is already included, so this step is optional.
4. **Run the analysis:** open `main_RFM.ipynb` from the project root.

### MySQL (optional)

`Others Code/importDataSQL.ipynb` reads its credentials from a `.env` file. Copy the template and fill in your own values:
```bash
cp .env.example .env
```
`.env` is git-ignored and is never committed.

## Data

DMEF Data Set 15 has 100,000 U.S. customers of a multi-channel catalog retailer, with orders and catalog contacts from 2004-12 to 2012-09. See `md/01-Data_Sets_Overview.md` for the field descriptions.
