# Dynamic Pricing, Demand Elasticity & Cost-to-Serve Optimization

**Author:** Divyansh Sahai  
**Institute:** Indian Institute of Foreign Trade (IIFT)  
**Course:** Master of Arts in Economics (Specialization in Trade & Finance), 2024–26  

---

## 1. Project Overview

An end-to-end dynamic pricing, demand elasticity, and profitability optimization system built in Python, SQL (PostgreSQL), statistical modelling, machine learning (XGBoost), and constrained numerical optimization (SciPy). Using historical transaction data from the UCI Online Retail II dataset, the project estimates product demand as a function of price and other variables, computes simulated cost-to-serve and product-level contribution, and recommends constrained profit-maximizing prices.

## 2. Business Problem & Objective

Retailers must balance the trade-off between higher per-unit margin and lower sales volume. Revenue alone does not determine profitability when fulfilment, handling, packaging, shipping, and order-processing costs vary across products. The objective is to:
- Estimate demand and price responsiveness across products.
- Quantify product-level cost-to-serve and contribution margins.
- Optimize prices under commercial constraints (price floors/ceilings, max % change, observed price support).
- Compare pricing under different business scenarios (price changes, cost shocks, demand shifts, revenue-max vs. contribution-max).

## 3. Dataset

- **Source:** UCI Machine Learning Repository — [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (`online_retail_II.xlsx`).
- **Raw size:** 1,067,371 rows × 8 columns across two sheets (`Year 2009-2010`, `Year 2010-2011`).
- **Date range:** 2009-12-01 to 2011-12-09.
- **Fields:** `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, `Country`.
- **Nature of data:** Observational transaction data (not a randomized pricing experiment). No real acquisition or fulfilment costs are included.

## 4. Project Structure

```text
Dynamic_Pricing_Demand_Elasticity_Cost_to_Serve_Optimization/
├── data/
│   ├── raw/                  # Original online_retail_II.xlsx (unmodified)
│   └── processed/            # Cleaned dev/holdout data, weekly features, train/val/test
├── notebooks/
│   └── main.ipynb            # Complete end-to-end analysis and modelling notebook
├── src/
│   └── step2_inspect.py      # Initial raw-file inspection script
├── outputs/                  # Model comparison, elasticity, profitability, optimization, scenarios
├── visualisations/           # Final charts (PNG)
├── documentation/            # Data dictionary, methodology, assumptions
└── README.md
```

## 5. Methodology & Workflow

1. **Inspection & Cleaning:** Remove cancellations (`C` invoices), non-positive quantities, non-positive prices, non-product StockCodes, and exact duplicates.
2. **Product Selection:** Select 50 products using **development-period data only** based on active weeks (≥ 40), total units (≥ 500), distinct prices (≥ 10), and price variation.
3. **Aggregation & Features:** Weekly product-level panel; lags (`lag_1`, `lag_2`, `lag_4`), shifted rolling statistics, price changes, and calendar features.
4. **Chronological Split:** Train (earliest), Validation (last 12 dev weeks), Test (holdout from 2011-06-01 onward) — no leakage.
5. **Demand Modelling:** Naive and moving-average baselines → pooled log-log OLS with product fixed effects → global XGBoost model.
6. **Evaluation:** MAE, RMSE, WAPE overall and by product/volume group.
7. **Elasticity:** Per-product log-log regressions with confidence intervals and quality flags.
8. **Cost-to-Serve:** Transparent, documented simulated cost assumptions separating per-unit and per-order costs.
9. **Optimization:** SciPy bounded minimization of negative expected contribution with price bounds, ±20% move cap, grid-search benchmark, and plausibility guards.
10. **Scenarios & SQL:** Five scenario analyses, PostgreSQL schema and queries, visualizations, and recommendation tables.

## 6. Data Cleaning & Product Selection

Documented cleaning rules applied to raw data (1,067,371 → 1,025,100 rows):
- Dropped cancellation invoices (`Invoice` starting with `C`): 19,494
- Dropped non-positive quantity: 3,457
- Dropped non-positive price: 2,750
- Dropped non-product StockCodes (`POST`, `D`, `M`, `BANK CHARGES`, `PAD`, `C2`, `DOT`, `AMAZONFEE`): 4,519
- Dropped exact duplicate rows: 12,051
- Retained rows with missing Customer ID (234,334) because the analysis is product-level, not customer-level.

Selected 50 products on dev-period data only.

## 7. Demand Modelling & Evaluation

Models trained on chronological split and evaluated on held-out test set:

| Model | Split | MAE | RMSE | WAPE |
|---|---|---|---|---|
| Naive | Val | 147.35 | 287.07 | 0.71 |
| Naive | Test | 146.33 | 282.24 | 0.63 |
| MovingAvg | Val | 133.99 | 244.79 | 0.65 |
| MovingAvg | Test | 125.67 | 236.78 | 0.55 |
| LogLog | Val | 118.48 | 233.96 | 0.54 |
| LogLog | Test | 127.14 | 260.14 | 0.54 |
| XGBoost | Val | 121.73 | 227.78 | 0.59 |
| XGBoost | Test | 127.99 | 236.13 | 0.56 |

- High-volume products: XGBoost outperformed MovingAvg (MAE 184.63 vs. 193.30).
- Low-volume products: MovingAvg outperformed XGBoost (MAE 60.70 vs. 71.66).
- XGBoost beat MovingAvg on 29 of 50 products.

## 8. Price Elasticity

- **Pooled log-log elasticity:** −3.041 (p < 0.001, 95% CI: −3.251 to −2.830).
- **Median product-level elasticity:** −3.206.
- **Confidence:** 43/50 High, 6 Low, 1 flagged as unreliable (positive estimate).
- **Caveat:** Estimates are observational price-response relationships, not proven causal elasticities due to potential price endogeneity.

## 9. Cost-to-Serve & Profitability

Simulated cost framework (explicitly documented as illustrative assumptions, not real costs):
- Acquisition cost = 55% of average selling price
- Packaging: £0.15/unit; Handling: £0.10/unit
- Shipping: £3.50/order; Order processing: £1.00/order (allocated per unit via observed units-per-order)

Key findings:
- **10 of 50 products** had negative contribution per unit under simulated costs.
- Top contributor: `22423` (£267,235.78 revenue; £101,732.60 contribution; 38% margin).
- Quadrant counts: 21 High Rev/High Contrib, 21 Low Rev/Low Contrib, 4 High Rev/Low Contrib, 4 Low Rev/High Contrib.

## 10. Price Optimization & Scenarios

- Optimized with `scipy.optimize.minimize_scalar` (bounded) and benchmarked against 50-point grid search.
- Constraints: observed price support, ±20% max change from reference price.
- **Plausibility guards** applied (implied elasticity sign, statistical confidence, non-trivial demand, bound-pinning).
- **17 of 50 recommendations accepted**; 33 flagged/rejected.
- On accepted products, mean contribution improved from **133.10 → 178.83**.
- **Scenarios (17 acceptable products):**
  - Base: 133.10 | +10% price: 120.50 | −10% price: 122.10 | Optimized: 178.83
  - +20% variable cost: optimal price rose on 16/17 products.
  - ±15% uniform demand shift: no change in optimal price (linear-in-demand objective).
  - Revenue-max vs. contribution-max prices differed on 14/17 products (mean −£0.17).

## 11. PostgreSQL Integration

Database `pricing_project` created and loaded with 7 tables:
- `products` (50 rows)
- `transactions` (61,682 rows)
- `product_week` (3,950 rows)
- `cost_assumptions` (50 rows)
- `elasticity` (50 rows)
- `optimization_results` (50 rows)
- `scenarios` (68 rows)

SQL queries executed for units sold, average price, weekly trends, revenue, and contribution by product.

## 12. Results Summary

- **Products analysed:** 50
- **Test WAPE:** Naive 0.634 | MovingAvg 0.545 | XGBoost 0.555
- **Pooled log-log elasticity:** −3.041
- **High-confidence elasticities:** 43/50
- **Negative unit contribution products:** 10
- **Acceptable price recommendations:** 17/50
- **Mean contribution improvement (accepted):** 133.10 → 178.83

## 13. Limitations & Assumptions

### Data limitations

- Observational transaction data; price coefficients are estimated price-response relationships, not causal elasticities. Promotions, customer-specific deals, and timing may confound price–demand relationships.
- No real acquisition, packaging, fulfilment, shipping, or servicing costs exist in the dataset. All cost figures are simulated documented assumptions.
- ~23% of transactions have missing Customer ID; retained because analysis is product-level.
- Cancellations, returns, non-positive prices/quantities, non-product codes, and exact duplicates were excluded from the positive-demand model.

### Modelling limitations

- XGBoost did not decisively beat the moving-average baseline out-of-sample (test WAPE 0.555 vs. 0.545). ML helped high-volume products but hurt low-volume ones.
- Hypothetical price predictions rely on bounded extrapolation (±20% and observed support).
- Only 17/50 optimization recommendations passed plausibility guards; the remaining 33 are flagged and should not be acted upon without validation.
- One product showed a positive (insignificant) elasticity estimate and was flagged as unreliable.
- A uniform ±15% demand shift does not change the optimal price under a linear-in-demand objective.

### Business implications

- Cost-to-serve materially changes product attractiveness; revenue rankings differ from contribution rankings.
- Product-specific pricing outperforms blanket moves: on acceptable products, ±10% uniform changes reduced mean contribution, while optimized prices raised it.
- A +20% variable-cost shock raises optimal price on 16/17 acceptable products.
- Revenue-maximizing and contribution-maximizing objectives produce different prices on 14/17 products.

### Reproducibility

- All results were produced by the actual pipeline; no metrics were invented or hard-coded.
- Random seeds fixed for XGBoost and sampling.
- Intermediate and output tables saved under `data/processed/` and `outputs/`; PostgreSQL tables persist the same results.

## 14. How to Reproduce

1. Install Anaconda and PostgreSQL.

2. Open Anaconda Prompt and create the environment:

conda create -n pricing_env python=3.11 -y
conda activate pricing_env
conda install -y pandas numpy scikit-learn statsmodels matplotlib scipy jupyter ipykernel sqlalchemy
pip install xgboost psycopg2-binary openpyxl
python -m ipykernel install --user --name pricing_env --display-name "Python (pricing_env)"

3. Download online_retail_II.xlsx from the UCI Machine Learning Repository (https://archive.ics.uci.edu/dataset/502/online+retail+ii) and place it in:
   data/raw/online_retail_II.xlsx

4. Launch Jupyter Notebook from the notebooks folder:

conda activate pricing_env
cd Desktop\Dynamic_Pricing_Demand_Elasticity_Cost_to_Serve_Optimization\notebooks
jupyter notebook

5. Open main.ipynb and run all cells top-to-bottom (Kernel -> Restart & Run All).
   Note: Set your PostgreSQL username and password in the Section 10 database connection cell before running that section.


## 15. Tech Stack & Deliverables

Tech Stack:

- Python 3.11
- Jupyter Notebook
- PostgreSQL + SQLAlchemy + psycopg2
- pandas, numpy
- scikit-learn
- statsmodels
- xgboost
- scipy
- matplotlib

Deliverables:

- notebooks/main.ipynb (complete end-to-end pipeline)
- data/processed/ (cleaned data, weekly features, train/val/test splits)
- outputs/model_comparison.csv
- outputs/product_level_evaluation.csv
- outputs/product_elasticity.csv
- outputs/product_profitability.csv
- outputs/price_optimization_results.csv
- outputs/final_pricing_recommendations.csv
- outputs/scenario_analysis.csv
- outputs/scenario_cost_change.csv
- outputs/scenario_demand_change.csv
- outputs/scenario_revenue_vs_contribution.csv
- visualisations/ (5 PNG charts)
- PostgreSQL database: pricing_project (7 tables)
- README.md
