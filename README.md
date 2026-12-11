# Customer Churn Analysis

A beginner-friendly end-to-end Data Analysis project using **Python**, **Pandas**, **Matplotlib**, and **Seaborn** to uncover why telecommunications customers leave and how to improve retention.

## Dataset

- **Source:** Public IBM Telco Customer Churn Dataset (`Telco-Customer-Churn.csv`)
- **Size:** 7,043 customer records across 21 columns (demographics, subscribed services, contract details, billing/payment information, and churn status)

## Project Structure

```text
Customer_Churn_Analysis/
├── .venv/                              # Python virtual environment
├── charts/                             # Generated visualizations (300 DPI PNG)
│   ├── 01_overall_churn_distribution.png
│   ├── 02_churn_by_contract_type.png
│   ├── 03_churn_by_tenure_group.png
│   ├── 04_churn_by_payment_method.png
│   └── 05_churn_by_monthly_charges.png
├── Telco-Customer-Churn.csv            # Raw dataset
├── cleaned_telco_customer_churn.csv    # Cleaned dataset exported by script
├── customer_churn_analysis.py          # Main Python analysis script
├── requirements.txt                    # Python dependencies
├── report.md                           # Detailed findings & recommendations
└── README.md                           # Project documentation & setup guide
```

## Key Findings Summary

- **Overall Churn Rate:** **26.54%** (`1,869` churned out of `7,043` customers; `5,174` stayed / `73.46%`).
- **Top 3 Churn Factors:**
  1. **0-12 Months Tenure:** **47.44%** churn rate (`1,037 / 2,186` customers; `55.48%` of all churn).
  2. **Electronic Check Payment Method:** **45.29%** churn rate (`1,071 / 2,365` customers; `57.30%` of all churn).
  3. **Month-to-Month Contracts:** **42.71%** churn rate (`1,655 / 3,875` customers; `88.55%` of all churn).
- **Monthly Charges Impact:** Churned customers paid an average of **`$74.44/month`** vs. **`$61.27/month`** for customers who stayed; customers in the `$70-120` tier churned at **35.36%**.

For full tables, pivot tables, charts, and business recommendations, see [`report.md`](report.md).

## How to Run the Project (Step by Step)

### 1. Open a Terminal in the Project Folder

Navigate to the project directory:

```powershell
cd C:\Users\ajays\Documents\Customer_Churn_Analysis
```

### 2. Activate the Virtual Environment (`.venv`)

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

*(If you ever recreate `.venv` from scratch, run `py -m venv .venv`, activate it, and run `pip install -r requirements.txt`.)*

### 3. Run the Analysis Script

With `.venv` activated, run:

```powershell
python customer_churn_analysis.py
```

*(Or run directly without activating via `.\.venv\Scripts\python.exe customer_churn_analysis.py`.)*

### 4. View Outputs

Running the script will:
1. Print data inspection, cleaning results, overall churn metrics, `groupby` summaries, pivot tables, and top 3 churn factors to the console.
2. Export the cleaned dataset to `cleaned_telco_customer_churn.csv`.
3. Save all 5 charts inside the `charts/` folder.
