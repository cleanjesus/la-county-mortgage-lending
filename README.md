# Who Gets the Keys?

### Mortgage applications and denials in Los Angeles County, 2024–2025

An end-to-end analysis of **~101K home-purchase mortgage applications** from official HMDA data — from raw federal downloads to a cleaned dataset, 20 publication-quality figures, and a written report.

Built for CECS 450 (Data Visualization). Designed as a portfolio piece for recruiters who want to see data cleaning, exploratory analysis, and clear communication in one place.

---

## Why this matters

Homeownership in LA is expensive, competitive, and uneven. Public HMDA records show **every** mortgage application lenders report — who applied, for how much, and whether they were approved or denied.

This project answers one question:

> **Where and why do home-purchase applications get denied, and what changed from 2024 to 2025?**

---

## Key findings

| Finding | Evidence |
|---|---|
| **Withdrawals beat denials** | ~27% of applications never become a loan; withdrawals are 2× denials |
| **Denial rate held flat** | 10.4% in both 2024 and 2025 |
| **Debt-to-income drives denials** | Top reason (37.7%); denials jump from ~7% to 20% once DTI hits 50% |
| **Affordability filters who applies** | Median applicant earns **$201K** — about 2× the area median family income |
| **Clear demographic gaps** | Black applicants denied **17.7%** vs **9.6%** for White applicants *(disparity, not proof of discrimination — no credit scores in public HMDA)* |
| **Loans got bigger and slightly cheaper** | Median loan $695K → $715K; median rate 6.625% → 6.500% |

---

## Key figures

**Withdrawals, not denials, are the bigger leak**

![Application outcomes by year](figures/c1_outcomes.png)

**Denials jump once debt-to-income crosses 50%**

![Denial rate by DTI band](figures/c3b_dti_denial_rate.png)

**Down-payment rules show up as exact LTV spikes**

![Combined LTV by loan type](figures/d4_cltv_density_by_loan_type.png)

**Lower income relative to the area median → higher denial risk**

![Denial rate by income vs area median](figures/c7_ami_denial_rate.png)

All 20 figures live in [`figures/`](figures/). Every chart in the notebook has a short, number-backed insight under it.

---

## What's in this repo

```
├── data/
│   ├── processed/          # Cleaned analysis file (41 columns)
│   └── DATA_DICTIONARY.md  # Every column explained
├── scripts/
│   ├── 01_download_data.sh # Pulls HMDA CSVs from the CFPB API
│   └── 02_clean_data.py    # Filter → decode → derive → validate
├── notebooks/              # Full report (code + insights)
├── figures/                # 20 PNGs (histograms, boxes, densities, bars)
├── report/                 # Exported HTML (print to PDF)
└── requirements.txt
```

**Not in the repo:** raw HMDA downloads (~177 MB). Re-download them with the script below.

---

## Stack

`Python` · `pandas` · `matplotlib` · `seaborn` · `jupyter` · HMDA / CFPB open data

---

## Quick start

```bash
# 1. Clone
git clone https://github.com/cleanjesus/la-county-mortgage-lending.git
cd la-county-mortgage-lending

# 2. Install
python3 -m pip install -r requirements.txt

# 3. Download raw data (~177 MB)
bash scripts/01_download_data.sh

# 4. Clean + validate
python3 scripts/02_clean_data.py

# 5. Open the report
jupyter notebook notebooks/Santiago_Jesus_Project2_Report.ipynb
```

Or skip the rebuild and open the finished HTML:

[`report/Santiago_Jesus_Project2_Report.html`](report/Santiago_Jesus_Project2_Report.html)

---

## Data source

[CFPB HMDA Data Browser](https://ffiec.cfpb.gov/data-browser/) — Los Angeles County, 2024 (final) and 2025 (preliminary snapshot).

---

**Jesus Santiago** · CECS 450 · October 2026
