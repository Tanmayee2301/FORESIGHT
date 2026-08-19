FORESIGHT --- Demand & Inventory Intelligence

A demand forecasting, inventory risk scoring and business-impact
analytics platform for NorthBay Living.

1. Project Overview

FORESIGHT converts historical sales/demand and inventory information
into actionable planning intelligence.

The system answers four operational questions:

What are we likely to sell?

Which products are at risk of stockout?

Which products are at risk of overstock?

What should the operations team do, and what is the financial
exposure?

The project was developed as a data-science engagement for NorthBay
Living, a direct-to-consumer home and lifestyle brand. The official
project brief requires demand forecasting, stockout/overstock risk
scoring, quantified rupee impact, a usable planning dashboard, a scoring
service and an executive readout.

2. Business Problem

NorthBay Living needs better inventory planning.

Two problems can occur at the same time:

Stockouts: popular products run out, causing lost sales and
customer dissatisfaction.

Overstock: slow-moving products accumulate, locking working
capital and potentially requiring markdowns.

FORESIGHT addresses this by connecting forecasting with inventory
decisioning instead of producing a forecast alone.

Business objective

Build a system that can:

Forecast future demand at SKU level.

Compare expected demand with available inventory.

Identify stockout and overstock risk.

Recommend operational actions.

Quantify sales at risk and capital/value at stake.

Present results through a business-friendly dashboard.

3. Project Objectives

Forecasting

Build a seasonal-naive baseline.

Engineer temporal, lag and rolling-demand features.

Train an XGBoost forecasting model.

Evaluate using time-aware validation.

Compare the final model against the baseline using WAPE.

Inventory intelligence

Calculate average and total forecast demand.

Calculate lead-time demand and safety stock.

Calculate reorder point and inventory coverage.

Score stockout and overstock risk.

Produce SKU-level recommendations.

Business impact

Estimate units at risk.

Calculate sales at risk.

Calculate capital locked in overstock.

Calculate total rupee value at stake.

Productization

Provide an interactive Streamlit dashboard.

Present outputs for operations, merchandising and finance.

Keep model outputs in reusable CSV artifacts.

4. Dataset & Project Outputs

Working dataset

The improved forecasting workflow was trained on a dataset containing:

73,100 rows

Store ID

Product ID

Date

Units Sold

Inventory

Price

Discount

Calendar features

Promotion/holiday information

Seasonality

Other categorical attributes

Forecast output

The future forecast currently contains:

5 stores

20 products

30 dates

3,000 forecast records

Calculation:

5 stores × 20 products × 30 days = 3,000 records

Risk output

The risk engine contains:

100 store-product records

5 stores

20 products

Validation output

The historical validation dataset contains:

14,020 records

5. Forecasting Methodology

The forecasting workflow follows this structure:

Historical Data
      ↓
Data Cleaning
      ↓
Feature Engineering
      ↓
Seasonal-Naive Baseline
      ↓
XGBoost Model
      ↓
Time-Aware Validation
      ↓
Model Comparison
      ↓
Future Demand Forecast

Feature engineering

The improved model uses:

Lag_1

Lag_7

Lag_14

Lag_30

Rolling_7

Rolling_14

Rolling_30

Year

Month

Day

DayOfWeek

WeekOfYear

Inventory

Price

Discount

Store

Product

Category

Weather

Holiday/Promotion

Seasonality

The purpose of the lag and rolling features is to give the model
information about recent demand behaviour and recurring patterns.

6. Model

Final forecasting model

XGBoost Regressor

XGBoost was selected because the problem contains nonlinear
relationships and a mixture of numerical, categorical and engineered
temporal features.

The model learns relationships between historical demand behaviour and
variables such as inventory, price, promotions, seasonality, store and
product.

7. Model Performance

Improved XGBoost

Metric         Result

MAE          7.35
RMSE         8.66
R²         0.9936
WAPE        5.40%
MAPE       20.44%

Seasonal-naive baseline

Metric     Baseline

MAE          119.91
RMSE         153.97
WAPE         87.84%

Baseline comparison

Metric     Seasonal Naive   Improved XGBoost

MAE                119.91           7.35
RMSE               153.97           8.66
WAPE               87.84%          5.40%

Reported WAPE improvement:

93.85%

This comparison is important because the project brief requires the
forecasting model to beat a seasonal-naive baseline.

8. Future Demand Forecast

The final system generates a 30-day future forecast.

Each forecast record is at:

Store × Product × Date

Example:

Store: S004
Product: P0005
Category: Toys
Date: 2024-01-02
Predicted Demand: 109.53

The daily predictions are aggregated into the risk layer to calculate:

Total forecast demand

Average forecast daily demand

Maximum forecast demand

Minimum forecast demand

9. Inventory Risk Scoring

Forecasting alone does not tell the operations team what to do.

FORESIGHT converts the forecast into decisions.

Main risk calculations

Average daily demand

Lead-time demand

Safety stock

Reorder point

Inventory coverage days

Demand-to-inventory ratio

Stockout risk

Overstock risk

Risk score

Units at risk

Sales at risk

Excess inventory units

Capital locked in overstock

Total value at stake

Current seeded risk result

Risk category          Current result

Risk records                      100
Overall High Risk                 100
Stockout High Risk                100
Overstock Low Risk                100
REORDER NOW                       100

The uniform risk result is retained as a genuine output of the current
dataset and assumptions rather than artificially changing the
distribution.

10. Business Impact

The latest business-impact calculation reports:

Business Metric                             Value

Products with price                           100
Total Sales at Risk             ₹4,579,323.75
Capital Locked in Overstock                 ₹0.00
Total Value at Stake            ₹4,579,323.75

The current value at stake is therefore driven by stockout exposure.

Example high-priority item

One current priority record is:

Store: S001
Product: P0011
Price: ₹90.89
Sales at Risk: ₹153,059.60
Recommendation: REORDER NOW

11. Dashboard

The Streamlit dashboard provides a business-facing interface with views
for:

Executive Dashboard

Sales Analytics

Demand Forecast

Product Intelligence

Store Analytics

Inventory Management

Stockout Risk

Overstock & Markdown

Recommendations

Model Intelligence

The dashboard is designed to move from:

Overview
   ↓
Forecast
   ↓
Inventory Position
   ↓
Risk
   ↓
Financial Exposure
   ↓
Recommended Action

12. Project Architecture

FORESIGHT/
│
├── data/
│   ├── raw/
│   │   └── retail_store_inventory.csv
│   │
│   └── processed/
│       └── cleaned_data.csv
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_forecasting.ipynb
│   └── 03_risk_scoring.ipynb
│
├── outputs/
│   ├── baseline_backtest_results.csv
│   ├── baseline_metrics.csv
│   ├── forecast_results.csv
│   ├── future_demand_forecast.csv
│   ├── foresight_master_data.csv
│   ├── recommendations.csv
│   ├── risk_scores.csv
│   ├── model_metrics.csv
│   └── foresight_xgb_improved.pkl
│
├── dashboard/
│   └── app.py
│
├── powerbi/
│
├── reports/
│
├── src/
│
├── README.md
└── requirements.txt

13. Output Files

File                                Purpose

foresight_master_data.csv         Master forecast/risk summary

future_demand_forecast.csv        30-day future forecast

forecast_results.csv              Historical actual vs predicted
validation results

risk_scores.csv                   Detailed inventory risk and
financial impact

recommendations.csv               Action-oriented recommendations

baseline_metrics.csv              Seasonal-naive baseline metrics

baseline_backtest_results.csv     Baseline backtest folds

model_metrics.csv                 Final model metrics

foresight_xgb_improved.pkl        Saved XGBoost model

14. Installation

1. Clone/download the project

git clone <YOUR_GITHUB_REPOSITORY_URL>
cd FORESIGHT

2. Create a virtual environment

Windows:

python -m venv .venv
.venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

15. Run the Dashboard

From the project root:

streamlit run dashboard/app.py

Or:

cd dashboard
streamlit run app.py

The Streamlit application will open in the browser.

16. Reproducing the Analysis

Recommended notebook order:

Notebook 1

01_data_understanding.ipynb

Purpose:

Load data

Inspect schema

Clean data

Explore demand

Identify data-quality issues

Create analysis-ready data

Notebook 2

02_forecasting.ipynb

Purpose:

Engineer temporal features

Build seasonal-naive baseline

Train XGBoost

Validate model

Generate future forecast

Save forecasting outputs

Notebook 3

03_risk_scoring.ipynb

Purpose:

Load future forecast

Combine forecast with inventory

Calculate risk

Calculate recommendations

Calculate business impact

Save risk outputs

17. Key Business Insight

The main value of FORESIGHT is not simply the model accuracy.

The complete chain is:

Demand Data
     ↓
Forecast
     ↓
Inventory Coverage
     ↓
Stockout / Overstock Risk
     ↓
Recommended Action
     ↓
₹ Financial Impact

This converts predictive analytics into operational decision support.

18. Limitations

The following limitations should be understood before production use:

The current future forecast horizon is 30 days.

The project brief gives 6--8 weeks as an example horizon.

A 7-day lead-time assumption is used where a lead-time value is
unavailable.

Current risk thresholds should be validated against real operational
service levels.

The current dataset is simulated/project data rather than live
NorthBay systems.

The financial exposure is an estimate based on available prices and
risk assumptions.

The current dashboard is a Streamlit application; a public
scoring-service URL must be deployed separately if required by the
evaluation.

Prediction intervals are not currently implemented.

19. Recommended Future Improvements

Potential improvements include:

Extend forecast horizon to 6--8 weeks.

Add calibrated prediction intervals.

Add model explainability / feature importance.

Add historical risk-outcome validation.

Add model monitoring.

Deploy the scoring service publicly.

Add authenticated operational access.

Connect the dashboard to a scheduled refresh pipeline.

Calibrate reorder thresholds using service-level targets.

20. Project Conclusion

FORESIGHT demonstrates an end-to-end demand and inventory analytics
workflow.

The improved XGBoost model achieved a reported WAPE of 5.40%,
compared with 87.84% for the seasonal-naive baseline.

The system then converts the forecast into inventory decisions and
financial exposure.

Current seeded results show:

3,000 future forecast records

100 inventory-risk records

100 high stockout-risk records

100 REORDER NOW recommendations

₹4,579,323.75 sales at risk

₹4,579,323.75 total value at stake

The project therefore moves beyond a standalone forecasting model and
provides a connected decision-support workflow for demand planning,
inventory risk and business prioritization.

