# Customer Churn Analysis Report

## 1. Executive Summary

This report analyzes customer retention and churn using the public IBM Telco Customer Churn dataset (`Telco-Customer-Churn.csv`, **7,043** customers). Across the entire customer base, **1,869 customers churned**, resulting in an overall churn rate of **26.54%**, while **5,174 customers stayed (73.46%)**.

Churn is heavily concentrated in specific customer segments. Customers in their **first 12 months (`0-12 Months`)** churn at **47.44%**, **Electronic check** users churn at **45.29%**, and **Month-to-month** contract holders churn at **42.71%** (accounting for **88.55%** of all churned customers).

---

## 2. Data Loading and Cleaning Summary

All data loading, inspection, and cleaning steps are implemented in `customer_churn_analysis.py` and output to `cleaned_telco_customer_churn.csv`:

- **Raw Dataset Dimensions:** `7,043` rows and `21` columns.
- **Duplicate Check:** `0` duplicate full rows and `0` duplicate `customerID` records.
- **Data Type & Missing Value Cleaning:**
  - String fields were stripped of leading/trailing whitespace.
  - `TotalCharges` was originally stored as text (`str`) and contained **11 blank values** (`NaN` after `pd.to_numeric(..., errors="coerce")`).
  - Inspection confirmed all 11 blank `TotalCharges` records belonged to brand-new customers with `tenure == 0` (no completed billing cycle yet). Those 11 entries were filled with `0.0`, converting `TotalCharges` to `float64` while preserving all `7,043` customer records.
- **Feature Engineering for Analysis:**
  - `ChurnFlag`: binary indicator (`1` for `Yes`, `0` for `No`).
  - `TenureGroup`: `0-12 Months`, `13-24 Months`, `25-48 Months`, `49-72 Months`.
  - `MonthlyChargesGroup`: `Low ($0-35)`, `Medium ($35-70)`, `High ($70-120)`.
- **Post-Cleaning Validation:** `0` remaining missing values across the cleaned dataset (`7,043` rows x `24` columns).

---

## 3. Overall Churn Rate

| Metric | Count | Percentage |
| :--- | ---: | ---: |
| **Total Customers** | 7,043 | 100.00% |
| **Customers Stayed (`No`)** | 5,174 | 73.46% |
| **Customers Churned (`Yes`)** | 1,869 | 26.54% |

![Overall Customer Churn Distribution](charts/01_overall_churn_distribution.png)

---

## 4. Segment-by-Segment Churn Analysis

### 4.1 Churn by Contract Type

| Contract Type | Total Customers | Stayed | Churned | Churn Rate (%) | Share of All Churn (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Month-to-month** | 3,875 | 2,220 | 1,655 | **42.71%** | 88.55% |
| **One year** | 1,473 | 1,307 | 166 | **11.27%** | 8.88% |
| **Two year** | 1,695 | 1,647 | 48 | **2.83%** | 2.57% |

- Month-to-month subscribers churn at **42.71%**, which is **3.79x** the rate of one-year contracts (**11.27%**) and **15.08x** the rate of two-year contracts (**2.83%**).

![Churn Rate by Contract Type](charts/02_churn_by_contract_type.png)

---

### 4.2 Churn by Tenure Group

| Tenure Group | Total Customers | Stayed | Churned | Churn Rate (%) | Share of All Churn (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **0-12 Months** | 2,186 | 1,149 | 1,037 | **47.44%** | 55.48% |
| **13-24 Months** | 1,024 | 730 | 294 | **28.71%** | 15.73% |
| **25-48 Months** | 1,594 | 1,269 | 325 | **20.39%** | 17.39% |
| **49-72 Months** | 2,239 | 2,026 | 213 | **9.51%** | 11.40% |

- Churn drops steadily as tenure increases: from **47.44%** in the first year down to **9.51%** among customers with over four years of tenure (`49-72 Months`).
- More than half of all churned customers (**1,037 out of 1,869**, or **55.48%**) leave within their first 12 months.

![Churn Rate by Tenure Group](charts/03_churn_by_tenure_group.png)

---

### 4.3 Churn by Payment Method

| Payment Method | Total Customers | Stayed | Churned | Churn Rate (%) | Share of All Churn (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Electronic check** | 2,365 | 1,294 | 1,071 | **45.29%** | 57.30% |
| **Mailed check** | 1,612 | 1,304 | 308 | **19.11%** | 16.48% |
| **Bank transfer (automatic)** | 1,544 | 1,286 | 258 | **16.71%** | 13.80% |
| **Credit card (automatic)** | 1,522 | 1,290 | 232 | **15.24%** | 12.41% |

- Customers paying via **Electronic check** churn at **45.29%**, nearly **3x higher** than customers on **Credit card (automatic)** (**15.24%**) and **Bank transfer (automatic)** (**16.71%**).

![Churn Rate by Payment Method](charts/04_churn_by_payment_method.png)

---

### 4.4 Churn by Monthly Charges

| Monthly Charges Tier | Total Customers | Stayed | Churned | Churn Rate (%) | Share of All Churn (%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Low (`$0-35`)** | 1,735 | 1,546 | 189 | **10.89%** | 10.11% |
| **Medium (`$35-70`)** | 1,725 | 1,312 | 413 | **23.94%** | 22.10% |
| **High (`$70-120`)** | 3,583 | 2,316 | 1,267 | **35.36%** | 67.79% |

**Monthly Charges Descriptive Statistics by Churn Status:**

| Churn Status | Count | Mean (`$`) | Median (`$`) | Min (`$`) | Max (`$`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Stayed (`No`)** | 5,174 | `$61.27` | `$64.43` | `$18.25` | `$118.75` |
| **Churned (`Yes`)** | 1,869 | `$74.44` | `$79.65` | `$18.85` | `$118.35` |

- Customers who churned paid **`$13.17` more per month on average** (`$74.44` vs `$61.27`).
- The High monthly charge tier (`$70-120`) accounts for **67.79%** (**1,267 of 1,869**) of all churned customers.

![Churn Analysis by Monthly Charges](charts/05_churn_by_monthly_charges.png)

---

### 4.5 Cross-Factor Pivot Tables (Churn Rate %)

**Contract Type vs. Tenure Group:**

| Contract Type | 0-12 Months | 13-24 Months | 25-48 Months | 49-72 Months |
| :--- | ---: | ---: | ---: | ---: |
| **Month-to-month** | 51.35% | 37.72% | 32.92% | 26.02% |
| **One year** | 10.48% | 8.12% | 10.62% | 12.93% |
| **Two year** | 0.00% | 0.00% | 2.19% | 3.33% |

**Payment Method vs. Contract Type:**

| Payment Method | Month-to-month | One year | Two year |
| :--- | ---: | ---: | ---: |
| **Bank transfer (automatic)** | 34.13% | 9.72% | 3.37% |
| **Credit card (automatic)** | 32.78% | 10.30% | 2.24% |
| **Electronic check** | **53.73%** | 18.44% | 7.74% |
| **Mailed check** | 31.58% | 6.82% | 0.79% |

**Monthly Charges Tier vs. Contract Type:**

| Monthly Charges Tier | Month-to-month | One year | Two year |
| :--- | ---: | ---: | ---: |
| **Low (`$0-35`)** | 24.29% | 3.12% | 0.78% |
| **Medium (`$35-70`)** | 35.33% | 7.82% | 2.11% |
| **High (`$70-120`)** | **52.69%** | 17.43% | 4.81% |

---

## 5. Top 3 Churn Factors

Based on the verified dataset metrics, the three strongest churn factors are:

1. **Early Customer Tenure (`0-12 Months`) — 47.44% Churn Rate**
   - **Supporting Numbers:** `1,037` of `2,186` customers in their first 12 months churned (`47.44%`), representing **55.48%** of all churned customers (`1,037 / 1,869`). By contrast, `49-72 Months` customers churned at only `9.51%` (`213 / 2,239`). When new customers (`0-12 Months`) are on month-to-month contracts, churn climbs to **51.35%**.
2. **Electronic Check Payment Method — 45.29% Churn Rate**
   - **Supporting Numbers:** `1,071` of `2,365` Electronic check users churned (`45.29%`), accounting for **57.30%** of all churned customers (`1,071 / 1,869`). Automatic payment methods have dramatically lower churn: `15.24%` for Credit card (automatic) and `16.71%` for Bank transfer (automatic).
3. **Month-to-Month Contract Type — 42.71% Churn Rate (Largest Volume & Widest Contract Gap)**
   - **Supporting Numbers:** `1,655` of `3,875` month-to-month customers churned (`42.71%`), representing **88.55%** of all churned customers (`1,655 / 1,869`). Two-year contract customers churned at only `2.83%` (`48 / 1,695`), a **39.88 percentage-point gap**. Combined with High monthly charges (`$70-120`), month-to-month churn reaches **52.69%**; combined with Electronic check, it reaches **53.73%**.

---

## 6. Business Recommendations

1. **Convert Month-to-Month Subscribers to 1-Year or 2-Year Contracts**
   - **Linked Finding:** Month-to-month customers generate **88.55% of all churn** (`1,655` customers, `42.71%` churn rate), and high-paying month-to-month customers (`$70-120`/month) churn at **52.69%**, compared to **17.43%** on 1-year and **4.81%** on 2-year plans in the same price tier.
   - **Action:** Offer targeted annual-plan upgrade incentives (such as a 10-15% monthly discount, 1 free month, or value-added security/support bundles) specifically to high-bill month-to-month customers.

2. **Build a High-Touch First-Year (`0-12 Months`) Onboarding & Retention Program**
   - **Linked Finding:** Customers in their first 12 months have the highest churn rate (**47.44%**) and account for **55.48%** (`1,037`) of all churners, peaking at **51.35%** for first-year month-to-month customers.
   - **Action:** Implement structured 30-, 60-, and 90-day onboarding check-ins, clear first-invoice explanations to prevent surprise charges, and a 6-month / 12-month loyalty reward to guide new customers past the high-risk first year.

3. **Migrate Electronic Check Users to Automatic Payment Methods**
   - **Linked Finding:** Electronic check users churn at **45.29%** (`1,071 / 2,365`, or **57.30%** of all churn), nearly triple the rate of automatic credit card (`15.24%`) and automatic bank transfer (`16.71%`) users.
   - **Action:** Offer a small recurring autopay bill credit (e.g., `$5/month` for switching to automatic credit card or bank transfer) and audit the electronic check workflow for payment failures, reminder gaps, or user friction.
