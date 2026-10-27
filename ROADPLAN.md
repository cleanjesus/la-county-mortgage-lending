# ROADPLAN: LA County Mortgage Lending (Project 2)

**Working title:** *Who Gets the Keys? Mortgage Applications and Denials in Los Angeles County, 2024–2025*

**Owner:** Jesus Santiago · CECS 450 · **Deadline:** Sat Oct 31, 2026, 11:59 PM (late work not accepted; unlimited attempts)

**Status (Mon Oct 26):** Data downloaded, profiled, and validated. **Next:** Phase 2 (cleaning script). Individual project; outside data sources are fine.

---

## 1. The plan in one paragraph

Use the federal Home Mortgage Disclosure Act (HMDA) records for every mortgage application in Los Angeles County in 2024 and 2025 (423,879 records) to answer one business question: **where and why do home-purchase mortgage applications get denied, and what changed from 2024 to 2025?**

The deliverable is the Project 2 report: a Jupyter notebook that uses pandas, Matplotlib, and Seaborn to build histograms, box plots, density plots, and bar plots, with a written insight under every figure, exported to PDF. Submit a complete version on **Thursday, Oct 29**, so Friday and Saturday are buffer. After the deadline, an optional cleaned-up version can go on GitHub as a portfolio project.

---

## 2. Scope

### 2.1 What the assignment requires

The Project 2 instructions (in `Course Materials/Assignment Instructions/`) require:

| Step | Requirement | How this project meets it |
|---|---|---|
| 1 | Choose a dataset | HMDA LA County 2024–2025 (official CFPB/FFIEC open data) |
| 2 | Load it into Python (e.g., Pandas) | `pd.read_csv(..., dtype=str)` on the cleaned file (Phase 2) |
| 3a | Histogram of numeric variables, experimenting with bin sizes and labels | Loan amount, income, interest rate, and loan-to-value, each with a bin-size experiment (Phase 3) |
| 3b | Box plot (median, quartiles, outliers) | Same four numeric variables, split by meaningful groups |
| 3c | Density plot | Same four numeric variables, comparing groups |
| 3d | Bar plot of category counts | Outcome, denial reason, loan type, debt-to-income band, applicant group |
| 4 | Write-up of insights for every plot | 3–5 sentence insight under each figure (template in Phase 4) |
| 5 | PDF report generated from the Python code and text | Notebook exported to HTML, then printed to PDF (Phase 4) |

### 2.2 PDF judgment call

Include the code in the PDF. The instructions ask for a report "generated from your Python code and any accompanying text," so the grader should see how each figure was made. Keep the PDF readable:

- Show the plotting cells and short summary/insight cells.
- Hide long intermediate dumps (`df.head(50)`, full value counts, loud warnings).
- Prefer small-multiple figure grids so the report stays around 12–15 pages.
- Title page / intro → data and cleaning summary → figures a–d with insights → key findings → limitations → references.

---

## 3. Verified facts about the data (checked Oct 26)

| Item | 2024 | 2025 |
|---|---|---|
| Raw records (all action types) | 199,965 | 223,914 |
| Columns | 99 | 99 |
| HMDA release used by the Data Browser | One Year dataset (final, adjusted) | Snapshot dataset (preliminary, may be revised) |
| Decisioned applications, all loan purposes (originated, approved-not-accepted, denied) | 141,308 | 152,070 |
| **Home-purchase applications** (analysis file, definition in Phase 2) | **51,375** | **49,469** |
| **Decisioned home-purchase applications** | **40,894** | **38,881** |
| Home-purchase denial rate | 10.4% | 10.4% |
| Lenders with decisioned home-purchase applications | 493 | 482 |
| Census tracts with applications | 2,440 | 2,448 |
| Rows matched to a lender name | 99.7% | 98.9% |
| Area median family income (LA MSA, from HMDA) | $98,200 | $106,600 |

Row counts in the downloaded files match the HMDA API's own aggregate counts exactly.

**Environment (verified):** Python 3.14.2, pandas 3.0.3, numpy 2.4.4, matplotlib 3.10.9, seaborn 0.13.2, ipykernel 7.2.0.

- SciPy is not installed. That's fine: Seaborn's `kdeplot` works without it (tested). Avoid `DataFrame.plot.kde()`, which needs SciPy.
- `nbconvert` is not installed. It's needed for the PDF export: `python3 -m pip install nbconvert`.

---

## 4. Folder structure

```
Project 2 - LA Mortgage Lending/
├── ROADPLAN.md                          ← this file
├── data/
│   ├── raw/                             ← untouched downloads (DONE, 177 MB, never edit)
│   │   ├── hmda_2024_la_county.csv
│   │   ├── hmda_2025_la_county.csv
│   │   ├── filers_2024_la_county.json   ← lender ID → lender name
│   │   └── filers_2025_la_county.json
│   ├── processed/                       ← created in Phase 2
│   │   └── home_purchase_apps_2024_2025.csv   ← 100,844 rows, ≈30–40 MB
│   └── DATA_DICTIONARY.md               ← created in Phase 2
├── scripts/
│   ├── 01_download_data.sh              ← reproduces data/raw
│   └── 02_clean_data.py                 ← raw → processed
├── notebooks/
│   └── Santiago_Jesus_Project2_Report.ipynb
├── figures/                             ← PNG copies of each figure (for the optional GitHub version)
└── report/
    └── Santiago_Jesus_Project2_Report.pdf      ← the graded submission
```

---

## 5. Schedule

| Phase | When | Output | Time |
|---|---|---|---|
| 1. Acquire and validate data | Mon Oct 26 | `data/raw` | Done |
| 2. Clean and engineer features | Tue Oct 27 | Processed CSV, data dictionary | 3–4 h |
| 3. Figures | Wed Oct 28 | Notebook with all four plot types | 3–4 h |
| 4. Write-up, PDF, **submit v1** | Thu Oct 29 | PDF submitted on Canvas | 2–3 h |
| Buffer | Fri Oct 30 – Sat Oct 31 (11:59 PM) | Fixes and resubmission if needed | — |
| 5. Optional GitHub version | After Oct 31 | Repo folder with README and figures | 1–2 h |

---

## 6. Phase 1: acquire and validate (DONE)

Save these commands as `scripts/01_download_data.sh` so anyone can rebuild the raw data:

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw

for y in 2024 2025; do
  # Every loan/application record in LA County (FIPS 06037), all action types
  curl -L -o "data/raw/hmda_${y}_la_county.csv" \
    "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?counties=06037&years=${y}&actions_taken=1,2,3,4,5,6,7,8"
  # Lender names (HMDA rows only carry a Legal Entity Identifier, "lei")
  curl -L -o "data/raw/filers_${y}_la_county.json" \
    "https://ffiec.cfpb.gov/v2/data-browser-api/view/filers?years=${y}&counties=06037"
done
```

---

## 7. Phase 2: clean and engineer features (Tue Oct 27)

### 7.1 Data quirks found during profiling (all must be handled)

1. **Text placeholders instead of blanks.** Missing values appear as `NA`, `Exempt`, or an empty string. Read every column as text (`dtype=str, keep_default_na=False`), then convert numeric columns explicitly. Special codes: `1111` = exempt, `8888` = not applicable, `9999` = no co-applicant.
2. **Most categories are numeric codes.** Map them to labels before plotting (lookup tables in 7.4). Official definitions: [HMDA LAR data fields](https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields).
3. **Loan amount and property value are rounded to $10,000 bins.** Every value is a bin midpoint (100% end in 5,000, e.g., $695,000). Histogram bin widths must be multiples of $10,000, or the chart shows a false sawtooth pattern. This becomes the "experiment with bin sizes" story in Phase 3.
4. **Income is in thousands of dollars** and includes zero or negative values (180 decisioned home-purchase rows in 2024, 221 in 2025) and extreme highs (max $45.6M in 2024, $62.9M in 2025). Treat ≤ 0 as missing; plot on a log scale or clip at the 99th percentile (about $2.0M); report medians, not means.
5. **Debt-to-income (DTI) mixes formats.** Values are either ranges (`<20%`, `20%-<30%`, `30%-<36%`, `50%-60%`, `>60%`) or exact integers from 36 to 49. Map them to ordered bands (code in 7.4).
6. **`loan_to_value_ratio` is the combined LTV** (called `combined_loan_to_value_ratio` in the HMDA docs). It's stored as text with mixed decimals (`80` and `80.00000`) and has impossible values (max 300 in 2024, 1,000 in 2025). Set values above 150 to missing.
7. **Pricing fields only exist for approved loans.** Interest rate, rate spread, and loan costs are blank for denied or withdrawn applications by design, so this isn't a data-quality problem. Some rates are 0; exclude rates ≤ 0 from rate charts. Loan costs have an extreme max ($4.1M in 2024), so clip them at the 99th percentile.
8. **Exact duplicate rows exist in the raw files (337 in 2024, 424 in 2025). Do not drop them.** Public HMDA has no application ID and its values are binned, so two different applications can look identical.
9. **Demographic fields have gaps.** "Race Not Available" is about 24% of decisioned home-purchase applications, so keep it as its own category. Small groups (under 100 applications per year) get combined or suppressed. Never show a rate based on fewer than 30 applications.
10. **No credit score and no application date.** Public HMDA has only the credit-score *model type* and the year. That means no monthly trends, and demographic gaps must be described as *disparities*, not proof of discrimination.
11. **The 2025 data is preliminary (Snapshot).** Say so in figure footnotes and the limitations section.
12. **A few lender IDs have no name** (about 1% of home-purchase rows). Label them "Other / unidentified lender."

### 7.2 Analysis file and subsets

**`home_purchase_apps_2024_2025.csv`** (100,844 rows: 51,375 in 2024 and 49,469 in 2025) keeps applications that meet all of these:

- Action taken 1–5 (originated, approved but not accepted, denied, withdrawn, incomplete). This excludes purchased loans and preapproval-only requests.
- Loan purpose = home purchase; first lien; not a home-equity line of credit.
- Owner-occupied (principal residence); single-family site-built (1–4 units).
- Not for a business purpose; not a reverse mortgage.

**Subsets used in the notebook:**

| Subset | Filter | Rows (2024 + 2025) | Used for |
|---|---|---|---|
| All applications | none | 100,844 | Outcome bar plot (C1) |
| Decisioned | `is_decisioned == 1` | 79,775 | Denial rates, denial reasons, most numeric plots |
| Originated | `is_originated == 1` | 68,255 | Interest rate and loan-cost plots |

**Metric definitions** (use the same definitions everywhere):

- **Denial rate** = denied ÷ (originated + approved-but-not-accepted + denied). This is the standard CFPB definition; withdrawn and incomplete applications are excluded from the denominator.
- **Origination rate** = originated ÷ all applications.
- **Withdrawal rate** = withdrawn ÷ all applications.

### 7.3 Derived fields to create

| Field | Definition |
|---|---|
| `year` | From `activity_year` |
| `outcome` | Originated / Approved, not accepted / Denied / Withdrawn / Incomplete |
| `is_decisioned`, `is_denied`, `is_originated`, `is_withdrawn`, `is_incomplete` | 0/1 flags |
| `loan_type_label` | Conventional / FHA / VA / USDA |
| `lender_name` | Joined from the filers JSON on `lei` |
| `income_usd` | `income × 1,000`, with ≤ 0 set to missing |
| `income_pct_ami` | `income_usd ÷ area median family income × 100` |
| `ami_band` | <80% (low/moderate income), 80–120%, 120–200%, >200% |
| `dti_band` | <20%, 20–29%, 30–35%, 36–43%, 44–49%, 50–60%, >60% (ordered) |
| `cltv` | Numeric combined LTV, with > 150 set to missing |
| `cltv_band` | ≤60, 60–80, 80–90, 90–95, 95–97, >97 |
| `jumbo` | `conforming_loan_limit == "NC"` (loan above the conforming limit) |
| `tract_income_level` | From `tract_to_msa_income_percentage`: Low (<50), Moderate (50–<80), Middle (80–<120), Upper (≥120) |
| `majority_minority_tract` | `tract_minority_population_percent > 50` |
| `applicant_group` | "Hispanic or Latino" if ethnicity is Hispanic; otherwise race from `derived_race`. Small groups combined into "Other / multiple"; missing labeled "Not provided" |
| `denial_reason_primary` | Decoded `denial_reason-1` (denied rows only) |
| `applicant_age` | Keep bands; `8888` set to missing |

### 7.4 Code skeleton for `scripts/02_clean_data.py`

The masks and checks below were run against the real files and pass.

```python
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data/raw", ROOT / "data/processed"
NA_TOKENS = {"NA": np.nan, "Exempt": np.nan, "": np.nan}

def to_num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.replace(NA_TOKENS), errors="coerce")

ACTION = {"1": "Originated", "2": "Approved, not accepted", "3": "Denied",
          "4": "Withdrawn", "5": "Incomplete"}
LOAN_TYPE = {"1": "Conventional", "2": "FHA", "3": "VA", "4": "USDA"}
DENIAL = {"1": "Debt-to-income ratio", "2": "Employment history", "3": "Credit history",
          "4": "Collateral", "5": "Insufficient cash", "6": "Unverifiable information",
          "7": "Incomplete application", "8": "Mortgage insurance denied", "9": "Other"}
DTI_BAND = {"<20%": "<20%", "20%-<30%": "20-29%", "30%-<36%": "30-35%",
            **{str(i): "36-43%" for i in range(36, 44)},
            **{str(i): "44-49%" for i in range(44, 50)},
            "50%-60%": "50-60%", ">60%": ">60%"}
DTI_ORDER = ["<20%", "20-29%", "30-35%", "36-43%", "44-49%", "50-60%", ">60%"]

frames = []
for year in (2024, 2025):
    df = pd.read_csv(RAW / f"hmda_{year}_la_county.csv", dtype=str, keep_default_na=False)
    filers = pd.DataFrame(json.loads((RAW / f"filers_{year}_la_county.json").read_text())["institutions"])
    df = df.merge(filers[["lei", "name"]].rename(columns={"name": "lender_name"}), on="lei", how="left")
    frames.append(df)
df = pd.concat(frames, ignore_index=True)
assert len(df) == 199_965 + 223_914

purchase_mask = (
    df["action_taken"].isin(list("12345"))
    & (df["loan_purpose"] == "1")
    & (df["occupancy_type"] == "1")
    & (df["lien_status"] == "1")
    & (df["derived_dwelling_category"] == "Single Family (1-4 Units):Site-Built")
    & (df["business_or_commercial_purpose"] != "1")
    & (df["reverse_mortgage"] != "1")
    & (df["open-end_line_of_credit"] != "1")
)
assert purchase_mask.sum() == 51_375 + 49_469

df["is_decisioned"] = df["action_taken"].isin(list("123")).astype(int)
assert (purchase_mask & (df["is_decisioned"] == 1)).sum() == 40_894 + 38_881

df["dti_band"] = pd.Categorical(df["debt_to_income_ratio"].map(DTI_BAND), categories=DTI_ORDER, ordered=True)
df["income_usd"] = to_num(df["income"]).where(lambda s: s > 0) * 1_000
df["cltv"] = to_num(df["loan_to_value_ratio"]).where(lambda s: s <= 150)
# ... remaining derived fields from 7.3, then:
# df.loc[purchase_mask, REPORT_COLS].to_csv(OUT / "home_purchase_apps_2024_2025.csv", index=False)
```

### 7.5 Validation checklist (fail loudly if any check breaks)

- [ ] Raw row counts: 199,965 (2024) and 223,914 (2025).
- [ ] Analysis file: 51,375 and 49,469 rows; decisioned subset 40,894 and 38,881 rows; denial rate 10.4% in both years.
- [ ] After cleaning: `income_usd > 0`, `cltv ≤ 150`, `interest_rate > 0` wherever present.
- [ ] Every coded field maps to a label (only `NA` and `Exempt` remain unmapped for DTI).
- [ ] Write `data/DATA_DICTIONARY.md` listing each output column, its meaning, and its unit.

---

## 8. Phase 3: figures (Wed Oct 28)

**Variables of interest.** Four numeric and five categorical (plus one optional).

- **Numeric:** loan amount, applicant income, interest rate (originated loans only), combined LTV.
- **Categorical:** outcome, primary denial reason, loan type, DTI band, applicant group; optionally, lender.

Use the decisioned subset unless a figure says otherwise. Organize the notebook by plot type (a–d) so the grader can check each requirement at a glance. Use small-multiple grids (`plt.subplots(2, 2)`) to keep the PDF around 12–15 pages.

**Shared style (top of the notebook):**

```python
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = {"Originated": "#4E79A7", "Approved, not accepted": "#A0CBE8",
           "Denied": "#F28E2B", "Withdrawn": "#BAB0AC", "Incomplete": "#79706E"}
usd = mtick.FuncFormatter(lambda x, _: f"${x/1e6:.1f}M" if x >= 1e6 else f"${x/1e3:.0f}K")
SOURCE = "Source: CFPB/FFIEC HMDA, Los Angeles County, 2024 (final) and 2025 (preliminary)"
```

### 8a. Histograms (requirement: experiment with bin sizes and labels)

| Figure | Variable | Bin-size experiment | What it should show |
|---|---|---|---|
| H1 | Loan amount | $25K vs $50K vs $100K bins, clipped at the 99th percentile (~$3.5M in 2024, ~$3.8M in 2025) | $25K bins show a fake sawtooth: values are $10K midpoints, so bins alternately hold 2 and 3 of them. $50K bins are honest. Add a line at the conforming limit ($1,149,825 in 2024; $1,209,750 in 2025, per FHFA). |
| H2 | Interest rate | 0.10 vs 0.125 vs 0.25 points | About 80–83% of rates sit exactly on 1/8-point steps (6.500, 6.625, 6.750...). 0.125 bins reveal the pricing grid; 0.10 bins create empty gaps. |
| H3 | Income | Linear axis vs log axis | Very right-skewed (median $197K; 99th percentile ~$2.0M). The log axis shows the real shape. Add a line at the area median family income ($98.2K). |
| H4 | Combined LTV | 1-point vs 5-point bins | 1-point bins show spikes at 80% (20% down), 96.5% (FHA's 3.5% down), and 100% (VA, no down payment). 5-point bins hide them. |

### 8b. Box plots (median, quartiles, outliers)

| Figure | Variable | Split by | What to point out |
|---|---|---|---|
| B1 | Loan amount (log axis) | Loan type | Medians are close (2024: conventional and VA $705K, FHA $665K). The real difference is in the upper tail, so point out which loan types produce the multi-million-dollar outliers. |
| B2 | Income (log axis) | Outcome (approved vs denied) | Denied applicants have a lower median income ($173K vs $201K in 2024), but the boxes overlap heavily (middle 50%: $117K–$278K vs $143K–$308K), so income alone doesn't explain denials. |
| B3 | Interest rate | Year × loan type | Overall median 6.625% in 2024 vs 6.5% in 2025. FHA (6.25%) and VA (6.125%) are below conventional (6.625%) in 2024. |
| B4 | Combined LTV | Outcome | Denied applicants put less money down: median LTV 83.6% vs 80%, and 22% vs 16% borrow more than 95% of the home's value (2024). |

### 8c. Density plots

Use `sns.kdeplot(..., common_norm=False)` so groups of different sizes can be compared by shape. Mention the `bw_adjust` choice in the write-up.

| Figure | Variable | Groups | What it should show |
|---|---|---|---|
| D1 | Loan amount (log axis) | 2024 vs 2025 | The whole curve shifts right (median $695K → $715K). |
| D2 | Income (log axis) | Approved vs denied | The denied curve sits further left. |
| D3 | Interest rate | 2024 vs 2025 | 2025 shifts left by about an eighth of a point. |
| D4 | Combined LTV | Loan type | Three distinct peaks (80, 96.5, 100). Note that KDE smooths away the exact spikes the histogram showed, which is a useful contrast with H4. |

### 8d. Bar plots (category counts)

| Figure | Variable | Notes |
|---|---|---|
| C1 | Outcome (all 100,844 applications) | The pipeline: in 2024, 68.0% originated, 18.6% withdrawn, 8.2% denied, 3.3% approved but not accepted, 1.8% incomplete. |
| C2 | Primary denial reason | Horizontal, sorted. 2024: DTI 38%, collateral 22%, incomplete application 11%. |
| C3 | DTI band (ordered, not sorted) | Annotate each bar with its denial rate to show the cliff above 50%. |
| C4 | Loan type | Conventional dominates; FHA is about 15%. |
| C5 | Applicant group | Composition only. The rates belong in the write-up with the disparity caveat. |
| C6 (optional) | Top 10 lenders | Horizontal, sorted by application count; shows market concentration. |

**Figure checklist (every chart):**

- The title states the takeaway (e.g., "Denials triple once DTI passes 50%"), not the chart type.
- Axis labels have units, with dollar and percent formatting.
- Tick labels are readable, and no text overlaps.
- A source line is included, and colors are consistent across figures.

---

## 9. Phase 4: write-up, PDF, and submission (Thu Oct 29)

### 9.1 Report outline (one notebook, rendered top to bottom)

1. **Title block:** project title, name, course, date.
2. **Business question and audience:** who cares (lenders, housing counselors, policymakers) and why (denials and withdrawals are lost revenue and lost homeownership).
3. **Data:** source links, year coverage, filters, cleaning summary (a short table of the quirks from 7.1 and how each was handled).
4. **Visualizations a–d:** each figure followed by its insight paragraph.
5. **Key findings:** 4–6 bullets.
6. **Limitations:** no credit scores; 2025 is preliminary; disparities ≠ discrimination; binned values; one county only.
7. **References:** HMDA Data Browser, HMDA field definitions, FHFA conforming loan limits.

### 9.2 Insight template (3–5 sentences per figure)

> **What it shows → the evidence (numbers) → why it matters for the business → caveat.**
>
> *Example (C3):* "Denial rates stay between 5% and 8% for DTI from 36% to 49%, then jump to 21% at 50–60% and 81% above 60% (2024). The jump lines up with the 50% maximum DTI that Fannie Mae's automated underwriting allows. For a lender, this means applicants just above 50% are the most fixable losses: paying down a debt or adding a co-borrower could move them back under the line. DTI is only one factor; public HMDA data has no credit scores."

### 9.3 Export to PDF

1. `python3 -m pip install nbconvert`
2. Restart the kernel and **Run All**; confirm there are no errors and every figure renders.
3. `python3 -m jupyter nbconvert --to html notebooks/Santiago_Jesus_Project2_Report.ipynb` (the bare `jupyter` command isn't on this Mac's PATH, but `python3 -m jupyter` works).
4. Open the HTML file in Chrome or Safari → Print → **Save as PDF** → `report/Santiago_Jesus_Project2_Report.pdf`.
5. Alternative (one step, larger install): `python3 -m pip install "nbconvert[webpdf]"`, then `python3 -m playwright install chromium`, then `python3 -m jupyter nbconvert --to webpdf ...`.
6. Keep plotting code visible; suppress long intermediate outputs such as `df.head(50)`. See section 2.2.

### 9.4 PDF quality check, then submit

- [ ] All four plot types are present, and every figure has an insight paragraph.
- [ ] No error tracebacks, warnings, or giant printed tables.
- [ ] Figures are readable at 100% zoom; nothing is cut off at page breaks.
- [ ] Name, course, and date on page 1.
- [ ] **Submit v1 on Canvas Thursday night.** Attempts are unlimited, so resubmit improvements Fri–Sat, but never miss the Sat 11:59 PM cutoff.

---

## 10. Phase 5 (optional, after the deadline): GitHub portfolio version

1. While building figures, also save each one: `fig.savefig(ROOT / "figures/h1_loan_amount.png", dpi=200, bbox_inches="tight")`.
2. Create a `python-portfolio` repo (same layout as your `r-portfolio`) with a `la-mortgage-lending/` folder containing:
   - `README.md` with *Business question, Data, Files, Key figures* (3–4 embedded PNGs), *Key insights*, and *How to reproduce* (run the two scripts, then the notebook).
   - The notebook, `scripts/`, `figures/`, and the processed CSV. At ≈30–40 MB, the CSV is under GitHub's 100 MB limit. To shrink it further, save it as `.csv.gz`; pandas reads that directly.
   - **Do not commit** `data/raw/` (177 MB). The download script rebuilds it. Add `data/raw/` to `.gitignore`.
3. **Interview talking points** (one line each):
   - "More LA home-purchase applications were withdrawn than denied, about 19% vs 8%."
   - "Denials jump at 50% DTI, the automated-underwriting limit; I'd target pre-qualification help there."
   - "Applicants below 80% of area median income were denied about 2.5× as often, and they made up only ~4.5% of applicants."
   - "I reported disparities carefully: public HMDA has no credit scores, so I didn't claim causes."

---

## 11. Preliminary findings to confirm after cleaning

These numbers come from the raw-data profiling on Oct 26 and should be recomputed from the processed file. Unless noted, they refer to decisioned home-purchase applications.

1. **The pipeline leaks more through withdrawals than denials.** Of all home-purchase applications, 18.6% were withdrawn and 8.2% denied in 2024 (19.3% and 8.2% in 2025).
2. **The purchase denial rate held steady** at 10.4% in both years. For context, the rate across all loan purposes fell from 27.1% to 24.1%.
3. **Loan purpose matters a lot (context for the introduction).** In 2024, denial rates were 42.3% for home improvement and 44.7% for "other purpose," against 12.8% for home purchase (all decisioned applications).
4. **The DTI cliff.** Denial rates were 5–8% for DTI from 36% to 49%, 21% at 50–60%, and 81% above 60% (2024). Curiosity worth checking: DTI under 20% is denied 14% of the time, higher than the middle bands.
5. **Top denial reasons (2024):** DTI 38%, collateral 22%, incomplete application 11%, unverifiable information 9%.
6. **Affordability.** The median applicant income ($197K) is about 2× the area median family income ($98.2K). Applicants under 80% of the area median were denied 20.8% of the time vs 8.4% for those above 200% (2024), and they were only ~4.5% of applicants.
7. **Neighborhood income.** Applications in low-income tracts were denied 15.0% of the time vs 9.4% in upper-income tracts (2024).
8. **Applicant demographics (disparity, not cause).** Denial rates: Black applicants 18.2%, White 10.1%, Asian 8.5% (2024). Majority-minority tracts showed *no* higher denial rate (10.2% vs 10.7%), so the gap appears at the applicant level rather than the neighborhood level.
9. **Loan products.** FHA loans were denied 13.3% of the time vs 9.8% for conventional. The typical LTV is 80% for conventional, 96.5% for FHA, and 100% for VA.
10. **Rates and prices.** The median interest rate fell from 6.625% to 6.5%. The median loan rose from $695K to $715K, and the median property value from $855K to $875K. About 14.5% of applications were jumbo loans.
11. **Market concentration.** About 490 lenders, with the top 10 handling roughly 40% of applications. United Wholesale Mortgage (listed as "United Shore Financial Services, LLC") and Rocket Mortgage lead.

---

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| No late submissions | Submit v1 Thursday; Fri–Sat are buffer |
| Sensitive demographic findings | "Disparity" wording, minimum-count rules, an explicit limitations section |
| 2025 data may be revised | Footnote it as preliminary |
| Small groups give noisy rates | Never show a rate based on fewer than 30 applications |
| pandas 3.0 behaves differently from older tutorials | Use `.loc` for assignments; read as `str` and convert explicitly; use `df["col"]` instead of `df.col` (names like `lt` clash with DataFrame methods) |
| Files too large for GitHub (optional phase) | Commit only the processed CSV (or `.csv.gz`); keep raw data out |

---

## 13. Definition of done

**A. Graded Project 2 (by Sat Oct 31, 11:59 PM)**

- [ ] Cleaning script runs end to end and passes every check in 7.5.
- [ ] Notebook has histograms, box plots, density plots, and bar plots for the chosen variables, with bin-size experiments.
- [ ] Every figure has an insight paragraph.
- [ ] PDF exported, checked, and submitted on Canvas.

**B. Optional GitHub version (after the deadline)**

- [ ] `la-mortgage-lending/` folder with README, notebook, scripts, figures, and the processed CSV.
- [ ] Raw data ignored; pushed to GitHub.

---

## 14. References

- HMDA Data Browser: https://ffiec.cfpb.gov/data-browser/
- HMDA Data Browser API: https://ffiec.cfpb.gov/documentation/api/data-browser/
- HMDA public field definitions and codes: https://ffiec.cfpb.gov/documentation/publications/loan-level-datasets/lar-data-fields
- HMDA Data Browser filter definitions: https://ffiec.cfpb.gov/documentation/tools/data-browser/data-browser-filters
- HMDA 2024 One Year national dataset notes: https://ffiec.cfpb.gov/data-publication/one-year-national-loan-level-dataset/2024
- FHFA conforming loan limits (for the jumbo reference line): https://www.fhfa.gov
