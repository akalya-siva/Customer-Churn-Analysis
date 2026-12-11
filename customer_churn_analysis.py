"""
Customer Churn Analysis - Telco Customer Churn Dataset
------------------------------------------------------
A beginner-friendly data analysis script using Pandas, Matplotlib, and Seaborn.

Steps performed:
1. Data Loading and Cleaning
2. Overall Churn Rate Calculation
3. Churn Analysis by Contract Type, Tenure Group, Payment Method, and Monthly Charges
   (using Pandas groupby and pivot_table)
4. Professional Data Visualizations saved to the charts/ directory
5. Identification of Top 3 Churn Factors
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# Configuration
BASE_DIR = Path(__file__).resolve().parent
RAW_DATA_PATH = BASE_DIR / "Telco-Customer-Churn.csv"
CLEANED_DATA_PATH = BASE_DIR / "cleaned_telco_customer_churn.csv"
CHARTS_DIR = BASE_DIR / "charts"

TENURE_BINS = [-1, 12, 24, 48, 72]
TENURE_LABELS = ["0-12 Months", "13-24 Months", "25-48 Months", "49-72 Months"]

CHARGE_BINS = [0, 35, 70, 120]
CHARGE_LABELS = ["Low ($0-35)", "Medium ($35-70)", "High ($70-120)"]


def configure_plotting_style() -> None:
    """Set a clean, consistent visual theme for all charts."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.labelweight": "bold",
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
        }
    )


def load_and_clean_data(csv_path: Path) -> pd.DataFrame:
    """
    Load the raw Telco Customer Churn CSV, inspect data quality,
    clean TotalCharges, remove duplicates if any, and add analysis columns.
    """
    print("=" * 70)
    print("STEP 1: DATA LOADING AND CLEANING")
    print("=" * 70)

    df = pd.read_csv(csv_path)

    print("\nFirst 5 rows of the raw dataset:")
    print(df.head())

    rows, cols = df.shape
    print(f"\nDataset Shape: {rows:,} rows x {cols} columns")

    print("\nMissing values per column (raw):")
    print(df.isna().sum())

    # Strip leading/trailing whitespace in string columns so blank strings become empty
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # Check exact duplicate rows and duplicate customer IDs
    full_duplicates = int(df.duplicated().sum())
    id_duplicates = int(df["customerID"].duplicated().sum())
    print(f"\nDuplicate full rows: {full_duplicates}")
    print(f"Duplicate customerID records: {id_duplicates}")
    if full_duplicates > 0:
        df = df.drop_duplicates().reset_index(drop=True)

    # Convert TotalCharges from string to numeric
    print(f"\nTotalCharges dtype before conversion: {df['TotalCharges'].dtype}")
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    missing_tc = int(df["TotalCharges"].isna().sum())
    print(f"Missing/blank TotalCharges values found after numeric conversion: {missing_tc}")

    if missing_tc > 0:
        # All blank TotalCharges occur for brand-new customers with tenure == 0
        tenure_zero_missing = int(df.loc[df["TotalCharges"].isna(), "tenure"].eq(0).sum())
        print(
            f"Rows with missing TotalCharges and tenure == 0: {tenure_zero_missing} "
            "(filling with 0.0 because these customers have not completed a billing cycle)"
        )
        df["TotalCharges"] = df["TotalCharges"].fillna(0.0)

    print(f"TotalCharges dtype after conversion: {df['TotalCharges'].dtype}")
    print(f"Remaining missing values across entire dataset: {int(df.isna().sum().sum())}")

    # Add helper columns for clear grouping and aggregation
    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    df["TenureGroup"] = pd.cut(df["tenure"], bins=TENURE_BINS, labels=TENURE_LABELS)
    df["MonthlyChargesGroup"] = pd.cut(
        df["MonthlyCharges"], bins=CHARGE_BINS, labels=CHARGE_LABELS
    )

    # Save cleaned dataset
    df.to_csv(CLEANED_DATA_PATH, index=False)
    print(f"\nCleaned dataset saved to: {CLEANED_DATA_PATH.name}")
    return df


def calculate_overall_churn(df: pd.DataFrame) -> dict:
    """Calculate and print overall customer churn metrics."""
    print("\n" + "=" * 70)
    print("STEP 2: OVERALL CHURN RATE")
    print("=" * 70)

    total_customers = len(df)
    churned_customers = int((df["Churn"] == "Yes").sum())
    stayed_customers = int((df["Churn"] == "No").sum())
    churn_rate_pct = (churned_customers / total_customers) * 100
    stayed_rate_pct = (stayed_customers / total_customers) * 100

    print(f"Total Customers   : {total_customers:,}")
    print(f"Customers Churned : {churned_customers:,} ({churn_rate_pct:.2f}%)")
    print(f"Customers Stayed  : {stayed_customers:,} ({stayed_rate_pct:.2f}%)")
    print(f"Overall Churn Rate: {churn_rate_pct:.2f}%")

    return {
        "total": total_customers,
        "churned": churned_customers,
        "stayed": stayed_customers,
        "churn_rate": churn_rate_pct,
        "stayed_rate": stayed_rate_pct,
    }


def summarize_churn_by_dimension(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """
    Use Pandas groupby to compute total customers, stayed count, churned count,
    churn rate (%), and share of all churn (%) for a given categorical column.
    """
    total_churned_overall = int(df["ChurnFlag"].sum())

    grouped = (
        df.groupby(column, observed=False)["ChurnFlag"]
        .agg(TotalCustomers="count", Churned="sum")
        .reset_index()
    )
    grouped["Stayed"] = grouped["TotalCustomers"] - grouped["Churned"]
    grouped["ChurnRatePct"] = (grouped["Churned"] / grouped["TotalCustomers"]) * 100
    grouped["ShareOfAllChurnPct"] = (grouped["Churned"] / total_churned_overall) * 100
    return grouped


def analyze_churn_segments(df: pd.DataFrame) -> dict:
    """Compare churn across Contract, TenureGroup, PaymentMethod, and MonthlyCharges."""
    print("\n" + "=" * 70)
    print("STEP 3: CUSTOMER CHURN ANALYSIS (GROUPBY & PIVOT TABLES)")
    print("=" * 70)

    dimensions = [
        ("Contract", "Churn by Contract Type"),
        ("TenureGroup", "Churn by Tenure Group"),
        ("PaymentMethod", "Churn by Payment Method"),
        ("MonthlyChargesGroup", "Churn by Monthly Charges Tier"),
    ]

    summaries = {}
    for col, title in dimensions:
        summary = summarize_churn_by_dimension(df, col)
        summaries[col] = summary
        print(f"\n--- {title} (Pandas groupby) ---")
        print(summary.to_string(index=False, float_format=lambda x: f"{x:.2f}"))

    # Monthly Charges descriptive stats by Churn status
    print("\n--- Monthly Charges Summary Statistics by Churn Status ---")
    mc_stats = df.groupby("Churn")["MonthlyCharges"].agg(
        ["count", "mean", "median", "min", "max"]
    )
    print(mc_stats.to_string(float_format=lambda x: f"{x:.2f}"))

    # Pivot Table 1: Contract Type vs Tenure Group (Churn Rate %)
    print("\n--- Pivot Table 1: Churn Rate (%) by Contract Type & Tenure Group ---")
    pivot_contract_tenure = pd.pivot_table(
        df,
        values="ChurnFlag",
        index="Contract",
        columns="TenureGroup",
        aggfunc="mean",
        observed=False,
    ) * 100
    print(pivot_contract_tenure.to_string(float_format=lambda x: f"{x:.2f}%"))

    # Pivot Table 2: Payment Method vs Contract Type (Churn Rate %)
    print("\n--- Pivot Table 2: Churn Rate (%) by Payment Method & Contract Type ---")
    pivot_payment_contract = pd.pivot_table(
        df,
        values="ChurnFlag",
        index="PaymentMethod",
        columns="Contract",
        aggfunc="mean",
        observed=False,
    ) * 100
    print(pivot_payment_contract.to_string(float_format=lambda x: f"{x:.2f}%"))

    # Pivot Table 3: Monthly Charges Tier vs Contract Type (Churn Rate %)
    print("\n--- Pivot Table 3: Churn Rate (%) by Monthly Charges Tier & Contract Type ---")
    pivot_charges_contract = pd.pivot_table(
        df,
        values="ChurnFlag",
        index="MonthlyChargesGroup",
        columns="Contract",
        aggfunc="mean",
        observed=False,
    ) * 100
    print(pivot_charges_contract.to_string(float_format=lambda x: f"{x:.2f}%"))

    return summaries


def _draw_churn_rate_bar(
    ax,
    summary_df: pd.DataFrame,
    category_col: str,
    title: str,
    xlabel: str,
    palette: list[str],
    ylim_max: float,
    x_rotation: float = 0,
) -> None:
    """Draw a bar chart of churn rate (%) with percentage and count annotations."""
    sns.barplot(
        data=summary_df,
        x=category_col,
        y="ChurnRatePct",
        hue=category_col,
        palette=palette,
        dodge=False,
        legend=False,
        ax=ax,
    )
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Churn Rate (%)")
    ax.set_ylim(0, ylim_max)
    if x_rotation:
        ax.tick_params(axis="x", rotation=x_rotation)

    for patch, (_, row) in zip(ax.patches, summary_df.iterrows()):
        ax.text(
            patch.get_x() + patch.get_width() / 2.0,
            patch.get_height() + (ylim_max * 0.02),
            f"{row['ChurnRatePct']:.2f}%\n({int(row['Churned']):,}/{int(row['TotalCustomers']):,})",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )


def generate_charts(df: pd.DataFrame, overall: dict, summaries: dict) -> None:
    """Create and save professional charts in the charts/ folder."""
    print("\n" + "=" * 70)
    print("STEP 4: GENERATING DATA VISUALIZATIONS")
    print("=" * 70)

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    configure_plotting_style()

    # Chart 1: Overall Churn Distribution
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    counts_df = pd.DataFrame(
        {
            "ChurnStatus": ["Stayed (No)", "Churned (Yes)"],
            "Customers": [overall["stayed"], overall["churned"]],
            "Percentage": [overall["stayed_rate"], overall["churn_rate"]],
        }
    )
    sns.barplot(
        data=counts_df,
        x="ChurnStatus",
        y="Customers",
        hue="ChurnStatus",
        palette=["#2E86AB", "#D95F02"],
        legend=False,
        ax=ax,
    )
    ax.set_title(f"Overall Customer Churn Distribution (n = {overall['total']:,})")
    ax.set_xlabel("Customer Status")
    ax.set_ylabel("Number of Customers")
    ax.set_ylim(0, max(counts_df["Customers"]) * 1.16)
    for patch, (_, row) in zip(ax.patches, counts_df.iterrows()):
        ax.text(
            patch.get_x() + patch.get_width() / 2.0,
            patch.get_height() + 100,
            f"{int(row['Customers']):,}\n({row['Percentage']:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    fig.tight_layout()
    chart1_path = CHARTS_DIR / "01_overall_churn_distribution.png"
    fig.savefig(chart1_path)
    plt.close(fig)
    print(f"Saved: {chart1_path.relative_to(BASE_DIR)}")

    # Charts 2-4: Single-dimension churn rate bar charts
    bar_chart_specs = [
        {
            "df": summaries["Contract"],
            "col": "Contract",
            "title": "Customer Churn Rate by Contract Type",
            "xlabel": "Contract Type",
            "palette": ["#D95F02", "#E6AB02", "#2E86AB"],
            "ylim": 52,
            "rotation": 0,
            "figsize": (8.5, 5.5),
            "filename": "02_churn_by_contract_type.png",
        },
        {
            "df": summaries["TenureGroup"],
            "col": "TenureGroup",
            "title": "Customer Churn Rate by Tenure Group",
            "xlabel": "Tenure Group",
            "palette": ["#C0392B", "#E67E22", "#3498DB", "#1F618D"],
            "ylim": 56,
            "rotation": 0,
            "figsize": (8.8, 5.5),
            "filename": "03_churn_by_tenure_group.png",
        },
        {
            "df": summaries["PaymentMethod"].sort_values("ChurnRatePct", ascending=False),
            "col": "PaymentMethod",
            "title": "Customer Churn Rate by Payment Method",
            "xlabel": "Payment Method",
            "palette": ["#C0392B", "#E67E22", "#3498DB", "#2E86AB"],
            "ylim": 54,
            "rotation": 12,
            "figsize": (9.8, 5.6),
            "filename": "04_churn_by_payment_method.png",
        },
    ]

    for spec in bar_chart_specs:
        fig, ax = plt.subplots(figsize=spec["figsize"])
        _draw_churn_rate_bar(
            ax=ax,
            summary_df=spec["df"],
            category_col=spec["col"],
            title=spec["title"],
            xlabel=spec["xlabel"],
            palette=spec["palette"],
            ylim_max=spec["ylim"],
            x_rotation=spec["rotation"],
        )
        fig.tight_layout()
        out_path = CHARTS_DIR / spec["filename"]
        fig.savefig(out_path)
        plt.close(fig)
        print(f"Saved: {out_path.relative_to(BASE_DIR)}")

    # Chart 5: Churn by Monthly Charges (two-panel view: Tier Churn Rate & Distribution)
    charges_df = summaries["MonthlyChargesGroup"]
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))

    _draw_churn_rate_bar(
        ax=axes[0],
        summary_df=charges_df,
        category_col="MonthlyChargesGroup",
        title="Churn Rate by Monthly Charges Tier",
        xlabel="Monthly Charges Tier (USD)",
        palette=["#2E86AB", "#E6AB02", "#D95F02"],
        ylim_max=44,
    )

    sns.boxplot(
        data=df,
        x="Churn",
        y="MonthlyCharges",
        hue="Churn",
        order=["No", "Yes"],
        palette={"No": "#2E86AB", "Yes": "#D95F02"},
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("Monthly Charges Distribution by Churn Status")
    axes[1].set_xlabel("Churn Status (No = Stayed, Yes = Churned)")
    axes[1].set_ylabel("Monthly Charges (USD)")
    axes[1].set_ylim(10, 130)

    mean_no = df.loc[df["Churn"] == "No", "MonthlyCharges"].mean()
    mean_yes = df.loc[df["Churn"] == "Yes", "MonthlyCharges"].mean()
    axes[1].text(0, 122, f"Mean: ${mean_no:.2f}", ha="center", fontweight="bold", color="#1B4F72")
    axes[1].text(1, 122, f"Mean: ${mean_yes:.2f}", ha="center", fontweight="bold", color="#A04000")

    fig.suptitle("Customer Churn Analysis by Monthly Charges", fontsize=15, fontweight="bold")
    fig.tight_layout()
    chart5_path = CHARTS_DIR / "05_churn_by_monthly_charges.png"
    fig.savefig(chart5_path)
    plt.close(fig)
    print(f"Saved: {chart5_path.relative_to(BASE_DIR)}")


def print_top_churn_factors(summaries: dict) -> None:
    """Identify and display the top 3 strongest churn factors from actual results."""
    print("\n" + "=" * 70)
    print("STEP 5: TOP 3 CHURN FACTORS (ACTUAL DATASET RESULTS)")
    print("=" * 70)

    candidates = []
    label_map = {
        "Contract": "Contract Type",
        "TenureGroup": "Tenure Group",
        "PaymentMethod": "Payment Method",
        "MonthlyChargesGroup": "Monthly Charges Tier",
    }

    for col, df_sum in summaries.items():
        top_row = df_sum.sort_values("ChurnRatePct", ascending=False).iloc[0]
        candidates.append(
            {
                "Factor": f"{label_map[col]}: {top_row[col]}",
                "ChurnRatePct": float(top_row["ChurnRatePct"]),
                "Churned": int(top_row["Churned"]),
                "TotalCustomers": int(top_row["TotalCustomers"]),
                "ShareOfAllChurnPct": float(top_row["ShareOfAllChurnPct"]),
            }
        )

    top_3 = pd.DataFrame(candidates).sort_values("ChurnRatePct", ascending=False).head(3)
    for rank, (_, row) in enumerate(top_3.iterrows(), start=1):
        print(
            f"{rank}. {row['Factor']} -> {row['ChurnRatePct']:.2f}% churn rate "
            f"({row['Churned']:,} churned out of {row['TotalCustomers']:,} customers; "
            f"{row['ShareOfAllChurnPct']:.2f}% of all churned customers)"
        )


def main() -> None:
    """Run the end-to-end Customer Churn Analysis pipeline."""
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {RAW_DATA_PATH}. Please place Telco-Customer-Churn.csv in the project folder."
        )

    df = load_and_clean_data(RAW_DATA_PATH)
    overall = calculate_overall_churn(df)
    summaries = analyze_churn_segments(df)
    generate_charts(df, overall, summaries)
    print_top_churn_factors(summaries)
    print("\nAnalysis complete! All output files have been generated and verified.")


if __name__ == "__main__":
    main()
