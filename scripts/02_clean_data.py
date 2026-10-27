"""Build the analysis-ready LA County HMDA home-purchase file."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUTPUT_FILE = OUT / "home_purchase_apps_2024_2025.csv"

YEARS = (2024, 2025)
RAW_COUNTS = {2024: 199_965, 2025: 223_914}
PURCHASE_COUNTS = {2024: 51_375, 2025: 49_469}
DECISIONED_COUNTS = {2024: 40_894, 2025: 38_881}
NA_TOKENS = {"NA": np.nan, "Exempt": np.nan, "": np.nan}

ACTION = {
    "1": "Originated",
    "2": "Approved, not accepted",
    "3": "Denied",
    "4": "Withdrawn",
    "5": "Incomplete",
}
LOAN_TYPE = {"1": "Conventional", "2": "FHA", "3": "VA", "4": "USDA"}
DENIAL = {
    "1": "Debt-to-income ratio",
    "2": "Employment history",
    "3": "Credit history",
    "4": "Collateral",
    "5": "Insufficient cash",
    "6": "Unverifiable information",
    "7": "Incomplete application",
    "8": "Mortgage insurance denied",
    "9": "Other",
}
DTI_BAND = {
    "<20%": "<20%",
    "20%-<30%": "20-29%",
    "30%-<36%": "30-35%",
    **{str(i): "36-43%" for i in range(36, 44)},
    **{str(i): "44-49%" for i in range(44, 50)},
    "50%-60%": "50-60%",
    ">60%": ">60%",
}
DTI_ORDER = [
    "<20%",
    "20-29%",
    "30-35%",
    "36-43%",
    "44-49%",
    "50-60%",
    ">60%",
]
AMI_ORDER = [
    "<80% (low/moderate income)",
    "80-120%",
    "120-200%",
    ">200%",
]
CLTV_ORDER = ["≤60%", "60-80%", "80-90%", "90-95%", "95-97%", ">97%"]
TRACT_INCOME_ORDER = [
    "Low (<50%)",
    "Moderate (50-<80%)",
    "Middle (80-<120%)",
    "Upper (≥120%)",
]

REPORT_COLS = [
    "year",
    "lei",
    "lender_name",
    "state_code",
    "county_code",
    "census_tract",
    "action_taken",
    "outcome",
    "is_decisioned",
    "is_denied",
    "is_originated",
    "is_withdrawn",
    "is_incomplete",
    "loan_type",
    "loan_type_label",
    "loan_amount",
    "property_value",
    "income_usd",
    "income_pct_ami",
    "ami_band",
    "debt_to_income_ratio",
    "dti_band",
    "cltv",
    "cltv_band",
    "interest_rate",
    "rate_spread",
    "total_loan_costs",
    "conforming_loan_limit",
    "jumbo",
    "derived_ethnicity",
    "derived_race",
    "applicant_group",
    "applicant_age",
    "denial_reason-1",
    "denial_reason_primary",
    "tract_population",
    "tract_minority_population_percent",
    "majority_minority_tract",
    "ffiec_msa_md_median_family_income",
    "tract_to_msa_income_percentage",
    "tract_income_level",
]


def to_num(series: pd.Series) -> pd.Series:
    """Convert HMDA text values to numbers after replacing known placeholders."""
    return pd.to_numeric(series.replace(NA_TOKENS), errors="coerce")


def load_raw() -> pd.DataFrame:
    """Read both raw files, attach lender names, and combine the years."""
    frames = []
    for year in YEARS:
        frame = pd.read_csv(
            RAW / f"hmda_{year}_la_county.csv",
            dtype=str,
            keep_default_na=False,
        )
        assert len(frame) == RAW_COUNTS[year], (
            f"{year} raw row count changed: {len(frame):,}"
        )

        payload = json.loads(
            (RAW / f"filers_{year}_la_county.json").read_text(encoding="utf-8")
        )
        filers = pd.DataFrame(payload["institutions"])
        assert not filers["lei"].duplicated().any(), f"Duplicate filer LEI in {year}"
        filer_names = filers[["lei", "name"]].rename(
            columns={"name": "lender_name"}
        )
        frame = frame.merge(
            filer_names,
            on="lei",
            how="left",
            validate="many_to_one",
        )
        frames.append(frame)

    combined = pd.concat(frames, ignore_index=True)
    assert len(combined) == sum(RAW_COUNTS.values())
    return combined


def filter_home_purchase(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the home-purchase applications defined in ROADPLAN section 7.2."""
    purchase_mask = (
        df["action_taken"].isin(list("12345"))
        & (df["loan_purpose"] == "1")
        & (df["occupancy_type"] == "1")
        & (df["lien_status"] == "1")
        & (
            df["derived_dwelling_category"]
            == "Single Family (1-4 Units):Site-Built"
        )
        & (df["business_or_commercial_purpose"] != "1")
        & (df["reverse_mortgage"] != "1")
        & (df["open-end_line_of_credit"] != "1")
    )
    filtered = df.loc[purchase_mask].copy()
    counts = (
        filtered.groupby("activity_year", observed=True).size().astype(int).to_dict()
    )
    assert counts == {str(year): count for year, count in PURCHASE_COUNTS.items()}, (
        f"Home-purchase counts changed: {counts}"
    )
    return filtered


def decode(df: pd.DataFrame) -> pd.DataFrame:
    """Decode the categorical codes needed in the report."""
    result = df.copy()
    result.loc[:, "year"] = to_num(result["activity_year"]).astype("int64")
    result.loc[:, "outcome"] = result["action_taken"].map(ACTION)
    result.loc[:, "loan_type_label"] = result["loan_type"].map(LOAN_TYPE)
    result.loc[:, "denial_reason_primary"] = result["denial_reason-1"].map(DENIAL)
    result.loc[:, "applicant_age"] = result["applicant_age"].replace(
        {"8888": pd.NA}
    )
    return result


def _applicant_group(df: pd.DataFrame) -> pd.Series:
    """Create broad, report-safe ethnicity/race groups."""
    groups = pd.Series("Other / multiple", index=df.index, dtype="string")
    hispanic = df["derived_ethnicity"] == "Hispanic or Latino"
    groups.loc[hispanic] = "Hispanic or Latino"

    non_hispanic = ~hispanic
    for race in ("Asian", "Black or African American", "White"):
        groups.loc[non_hispanic & (df["derived_race"] == race)] = race

    unavailable = df["derived_race"].isin(
        ["Race Not Available", "Free Form Text Only"]
    )
    groups.loc[non_hispanic & unavailable] = "Not provided"
    return groups


def derive(df: pd.DataFrame) -> pd.DataFrame:
    """Create flags, cleaned numeric fields, and ordered analysis bands."""
    result = df.copy()

    result.loc[:, "is_decisioned"] = result["action_taken"].isin(
        list("123")
    ).astype("int8")
    result.loc[:, "is_denied"] = (result["action_taken"] == "3").astype("int8")
    result.loc[:, "is_originated"] = (result["action_taken"] == "1").astype(
        "int8"
    )
    result.loc[:, "is_withdrawn"] = (result["action_taken"] == "4").astype(
        "int8"
    )
    result.loc[:, "is_incomplete"] = (result["action_taken"] == "5").astype(
        "int8"
    )

    # pandas 3.0 will not replace an Arrow string column with numeric values
    # through .loc, so retain the converted Series, drop the text columns, and
    # then add fresh numeric columns below.
    loan_amount = to_num(result["loan_amount"])
    property_value = to_num(result["property_value"])
    income = to_num(result["income"]).where(lambda values: values > 0) * 1_000
    area_income = to_num(result["ffiec_msa_md_median_family_income"])
    cltv = to_num(result["loan_to_value_ratio"]).where(
        lambda values: values <= 150
    )
    interest_rate = to_num(result["interest_rate"]).where(
        lambda values: values > 0
    )
    rate_spread = to_num(result["rate_spread"])
    total_loan_costs = to_num(result["total_loan_costs"])
    tract_minority = to_num(result["tract_minority_population_percent"])
    tract_population = to_num(result["tract_population"])
    tract_income = to_num(result["tract_to_msa_income_percentage"])

    result = result.drop(
        columns=[
            "loan_amount",
            "property_value",
            "ffiec_msa_md_median_family_income",
            "loan_to_value_ratio",
            "interest_rate",
            "rate_spread",
            "total_loan_costs",
            "tract_minority_population_percent",
            "tract_population",
            "tract_to_msa_income_percentage",
        ]
    )
    result.loc[:, "loan_amount"] = loan_amount
    result.loc[:, "property_value"] = property_value
    result.loc[:, "income_usd"] = income
    result.loc[:, "ffiec_msa_md_median_family_income"] = area_income
    result.loc[:, "income_pct_ami"] = income.div(area_income).mul(100)

    result.loc[:, "ami_band"] = pd.cut(
        result["income_pct_ami"],
        bins=[-np.inf, 80, 120, 200, np.inf],
        labels=AMI_ORDER,
        right=False,
        ordered=True,
    )
    result.loc[:, "dti_band"] = pd.Categorical(
        result["debt_to_income_ratio"].map(DTI_BAND),
        categories=DTI_ORDER,
        ordered=True,
    )

    result.loc[:, "cltv"] = cltv
    result.loc[:, "cltv_band"] = pd.cut(
        result["cltv"],
        bins=[-np.inf, 60, 80, 90, 95, 97, np.inf],
        labels=CLTV_ORDER,
        right=True,
        ordered=True,
    )
    result.loc[:, "interest_rate"] = interest_rate
    result.loc[:, "rate_spread"] = rate_spread
    result.loc[:, "total_loan_costs"] = total_loan_costs

    result.loc[:, "jumbo"] = (
        result["conforming_loan_limit"] == "NC"
    ).astype("int8")
    result.loc[:, "tract_minority_population_percent"] = tract_minority
    result.loc[:, "majority_minority_tract"] = (
        tract_minority > 50
    ).astype("int8")
    result.loc[:, "tract_population"] = tract_population
    result.loc[:, "tract_to_msa_income_percentage"] = tract_income
    result.loc[:, "tract_income_level"] = pd.cut(
        tract_income,
        bins=[-np.inf, 50, 80, 120, np.inf],
        labels=TRACT_INCOME_ORDER,
        right=False,
        ordered=True,
    )
    result.loc[:, "applicant_group"] = _applicant_group(result)
    result.loc[:, "lender_name"] = result["lender_name"].fillna(
        "Other / unidentified lender"
    )
    return result


def validate(df: pd.DataFrame) -> None:
    """Fail loudly if row counts, mappings, or cleaned ranges drift."""
    purchase_counts = df.groupby("year", observed=True).size().astype(int).to_dict()
    assert purchase_counts == PURCHASE_COUNTS, (
        f"Analysis row counts changed: {purchase_counts}"
    )

    decisioned = df.loc[df["is_decisioned"] == 1]
    decisioned_counts = (
        decisioned.groupby("year", observed=True).size().astype(int).to_dict()
    )
    assert decisioned_counts == DECISIONED_COUNTS, (
        f"Decisioned row counts changed: {decisioned_counts}"
    )

    denial_rates = decisioned.groupby("year", observed=True)["is_denied"].mean()
    rounded_rates = (denial_rates * 100).round(1).to_dict()
    assert rounded_rates == {2024: 10.4, 2025: 10.4}, (
        f"Denial rates changed: {rounded_rates}"
    )

    assert df["income_usd"].dropna().gt(0).all()
    assert df["cltv"].dropna().le(150).all()
    assert df["interest_rate"].dropna().gt(0).all()
    assert df["outcome"].notna().all(), "Unmapped action_taken code"
    assert df["loan_type_label"].notna().all(), "Unmapped loan_type code"

    unmapped_dti = set(
        df.loc[df["dti_band"].isna(), "debt_to_income_ratio"].unique()
    )
    assert unmapped_dti <= {"NA", "Exempt"}, (
        f"Unexpected unmapped DTI values: {unmapped_dti}"
    )
    valid_denial_codes = set(DENIAL) | {"10", "1111", "NA", "Exempt", ""}
    unexpected_denial_codes = set(df["denial_reason-1"].unique()) - valid_denial_codes
    assert not unexpected_denial_codes, (
        f"Unexpected denial reason codes: {unexpected_denial_codes}"
    )


def write_outputs(df: pd.DataFrame) -> None:
    """Write the curated report dataset and print a compact build summary."""
    missing_columns = set(REPORT_COLS) - set(df.columns)
    assert not missing_columns, f"Missing report columns: {sorted(missing_columns)}"
    OUT.mkdir(parents=True, exist_ok=True)
    df.loc[:, REPORT_COLS].to_csv(OUTPUT_FILE, index=False)

    counts = df.groupby("year", observed=True).size().astype(int)
    decisioned = df.loc[df["is_decisioned"] == 1]
    rates = (
        decisioned.groupby("year", observed=True)["is_denied"].mean().mul(100)
    )
    for year in YEARS:
        print(
            f"{year}: {counts.loc[year]:,} applications; "
            f"{rates.loc[year]:.1f}% denial rate"
        )
    print(
        f"Wrote {len(df):,} rows and {len(REPORT_COLS)} columns to "
        f"{OUTPUT_FILE.relative_to(ROOT)} "
        f"({OUTPUT_FILE.stat().st_size / 1_000_000:.1f} MB)"
    )


def main() -> None:
    """Run the complete raw-to-processed pipeline."""
    df = load_raw()
    df = filter_home_purchase(df)
    df = decode(df)
    df = derive(df)
    validate(df)
    write_outputs(df)


if __name__ == "__main__":
    main()
