# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

BUS 513 Customer Analytics (University of Washington) final project. Business question: **"Who will buy again?"** RFM (Recency, Frequency, Monetary) scores are built from DMEF Data Set 15 (catalog retailer, 100,000 U.S. customers, 2004-12 to 2012-09) and evaluated with lift and cumulative gains tables. This is a course analysis project, not a software package: there are no tests, build system or CI.

## Pipeline

1. **Raw data** — `data/DMEF DATA SET 15/` (order lines, offer xref, mail file). `3_DMEF_mailfile.txt` (75 MB) is git-ignored; restore it with:
   ```bash
   unzip -n "data/DMEF DATA SET 15.zip" -d "data/DMEF DATA SET 15" -x "__MACOSX/*"
   ```
2. **Customer table** — `Others Code/build_customer_table.py` (and `.ipynb` twin) cleans orders and writes `customer_table.csv` + `clean_orders.csv`. Note: it reads inputs from and writes outputs to **its own folder** (`DATA_DIR = dirname(__file__)`), not `data/` or `output/`; the committed copies live in `output/`.
3. **Analysis** — `main_RFM.ipynb` (run from the project root) reads `output/customer_table.csv`, scores RFM via `utils/rfm_utils.py`, and writes `output/rfm_score.csv`, `output/Lifts_Gains.csv`, `output/Gains_Table.csv`, and (Section 7.4, 70/30 customer split matching the ML notebooks: `test_size=0.30, stratify=buyer, random_state=42`) `output/Gains_Table_Test.csv`.

## Key design decisions (keep consistent)

- **Time windows** (see `md/02-Time_Window_Design.md`): `CUTOFF = 2011-09-17`; predictors use only orders **before** the cutoff; target `buyer` = ordered in `[CUTOFF, CUTOFF + 12 months)`; catalogs counted in the year before the cutoff. Never let post-cutoff data leak into predictors.
- **Scoring**: 5 = best. Recency: smaller `recency_days` is better. ~80% of customers ordered once, so **Frequency uses custom bins**, not quintiles (quintile ties would be broken by Recency).
- **Lift/gains**: cells sorted by response rate; lift = response_rate / baseline × 100; cells with fewer than `MIN_CELL_SIZE = 30` customers are excluded.
- `customer_table.csv` has 85,049 customers (those who bought before the cutoff).

## Layout notes

- `utils/rfm_utils.py` — course helpers (`getDataFrame`, `scoring`, `getIndependentScore`). It differs from `RFM_Example/rfm_utils.py`; the `utils/` version is the one the project uses.
- `RFM_Example/` — the course's reference example on BBB data; treat as read-only reference.
- `md/` — project notes; `doc/` — assignment and data set descriptions (Word/PDF); `SQL/data_check.sql` — data quality checks.
- `Others Code/importDataSQL.ipynb` — optional MySQL load; credentials come from `.env` (copy `.env.example`). Never commit `.env` or print its values.

## Conventions

- Python with pandas, numpy, matplotlib, seaborn, Jupyter (`pip install pandas numpy matplotlib seaborn jupyter`).
- Write code comments, notebook markdown and docs in plain English, matching the existing style (short sentences, explain the "why").
- When editing `main_RFM.ipynb`, keep the section numbering (1–8) and update any written findings (e.g. the 7.3 answers, Section 8 summary) if the numbers change.
