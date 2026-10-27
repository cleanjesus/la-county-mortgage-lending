# Data Dictionary

`processed/home_purchase_apps_2024_2025.csv` contains one row per reported
2024 or 2025 HMDA application that meets the project's home-purchase filter.
Missing numeric values are blank in the CSV. Raw fields come from the
CFPB/FFIEC HMDA loan/application register; derived fields are created by
`scripts/02_clean_data.py`.

| Column | Meaning | Unit / values | Source |
|---|---|---|---|
| `year` | HMDA reporting year | Calendar year | Derived from `activity_year` |
| `lei` | Legal Entity Identifier for the reporting lender | Identifier | Raw HMDA |
| `lender_name` | Institution name matched to the lender LEI; unmatched LEIs are labeled `Other / unidentified lender` | Text | HMDA filers JSON, derived fill |
| `state_code` | Two-digit state FIPS code | FIPS code | Raw HMDA |
| `county_code` | Five-digit county FIPS code | FIPS code | Raw HMDA |
| `census_tract` | 11-digit census tract identifier | Census GEOID | Raw HMDA |
| `action_taken` | Original HMDA action-taken code | `1`–`5` | Raw HMDA |
| `outcome` | Decoded application outcome | Originated; Approved, not accepted; Denied; Withdrawn; Incomplete | Derived from `action_taken` |
| `is_decisioned` | Whether the lender made a credit decision | 1 = action 1–3; 0 = otherwise | Derived |
| `is_denied` | Whether the application was denied | 1 = denied; 0 = otherwise | Derived |
| `is_originated` | Whether the loan originated | 1 = originated; 0 = otherwise | Derived |
| `is_withdrawn` | Whether the applicant withdrew the application | 1 = withdrawn; 0 = otherwise | Derived |
| `is_incomplete` | Whether the file closed for incompleteness | 1 = incomplete; 0 = otherwise | Derived |
| `loan_type` | Original HMDA loan-type code | `1`–`4` | Raw HMDA |
| `loan_type_label` | Decoded loan program | Conventional; FHA; VA; USDA | Derived from `loan_type` |
| `loan_amount` | Reported loan amount | US dollars; HMDA $10,000 midpoint bins | Cleaned raw HMDA |
| `property_value` | Reported value of the property securing the loan | US dollars | Cleaned raw HMDA |
| `income_usd` | Gross annual applicant income; nonpositive values are missing | US dollars | Derived from HMDA `income` × 1,000 |
| `income_pct_ami` | Applicant income as a share of area median family income | Percent | Derived |
| `ami_band` | Applicant income category relative to area median income | <80%; 80–120%; 120–200%; >200% | Derived |
| `debt_to_income_ratio` | Original reported debt-to-income value or range | Percent/range text; `NA` or `Exempt` when unavailable | Raw HMDA |
| `dti_band` | Ordered debt-to-income category | <20%; 20–29%; 30–35%; 36–43%; 44–49%; 50–60%; >60% | Derived |
| `cltv` | Combined loan-to-value ratio; values above 150 are missing | Percent | Cleaned from `loan_to_value_ratio` |
| `cltv_band` | Ordered combined loan-to-value category | ≤60%; 60–80%; 80–90%; 90–95%; 95–97%; >97% | Derived |
| `interest_rate` | Loan interest rate; nonpositive values are missing | Percentage points | Cleaned raw HMDA |
| `rate_spread` | Difference between the loan APR and the applicable average prime offer rate | Percentage points | Cleaned raw HMDA |
| `total_loan_costs` | Total borrower-paid loan costs | US dollars | Cleaned raw HMDA |
| `conforming_loan_limit` | Whether the loan amount is within the applicable conforming limit | `C` = conforming; `NC` = nonconforming | Raw HMDA |
| `jumbo` | Whether the loan is above the conforming limit | 1 = nonconforming; 0 = conforming/other | Derived |
| `derived_ethnicity` | CFPB-derived applicant ethnicity | HMDA category text | Raw HMDA derived field |
| `derived_race` | CFPB-derived applicant race | HMDA category text | Raw HMDA derived field |
| `applicant_group` | Broad analysis group; Hispanic ethnicity overrides race, small/multiple groups are combined, and unavailable race is `Not provided` | Hispanic or Latino; Asian; Black or African American; White; Other / multiple; Not provided | Derived |
| `applicant_age` | Applicant age band; code `8888` is missing | <25; 25–34; 35–44; 45–54; 55–64; 65–74; >74 | Cleaned raw HMDA |
| `denial_reason-1` | Original primary denial-reason code | HMDA code; `10`/`1111` mean not applicable/exempt | Raw HMDA |
| `denial_reason_primary` | Decoded primary denial reason for denied applications | DTI; employment; credit; collateral; cash; unverifiable information; incomplete application; mortgage insurance; other | Derived from `denial_reason-1` |
| `tract_population` | Population of the property's census tract | People | Cleaned raw HMDA |
| `tract_minority_population_percent` | Share of tract residents in racial/ethnic minority groups | Percent | Cleaned raw HMDA |
| `majority_minority_tract` | Whether more than half of tract residents are in minority groups | 1 = yes; 0 = no | Derived |
| `ffiec_msa_md_median_family_income` | FFIEC median family income for the property's metropolitan area | US dollars per year | Cleaned raw HMDA |
| `tract_to_msa_income_percentage` | Tract median family income relative to metropolitan-area median family income | Percent | Cleaned raw HMDA |
| `tract_income_level` | Ordered tract income category | Low (<50%); Moderate (50–<80%); Middle (80–<120%); Upper (≥120%) | Derived |
