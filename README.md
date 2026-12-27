# Banking Customer Journey Sankey Analytics

An end-to-end data visualization and analytics project tracking **100,000 synthetic banking customers** (**349,915 event rows**, **249,915 transitions**) from initial onboarding channels to final product adoption or drop-off.

## Tech Stack
* **Python** — Large-scale synthetic clickstream & branch-visit data generation
* **pandas** — Sessionization, transition pair extraction, drop-off rate calculation, and time-to-conversion analysis
* **Plotly** — Interactive multi-chart dashboard (Sankey Diagram, Drop-off Rate Bar Chart, Time-to-Conversion Histogram)
* **D3.js** — Standalone, cycle-free step-by-step web Sankey diagram with interactive hover tooltips

## Key Insights (100,000 Customers)
* **Total Converted Customers:** 35,238 (**35.24%**)
* **Average Time to Conversion:** **15.05 hours**
* **Biggest Drop-off Rate (%):** **Account Page (30.21%)**, followed by **Call Center (30.02%)** and **KYC Upload (29.76%)**
* **Highest Drop-off Volume:** **KYC Upload** (16,157 customers)

## Project Structure
* `generate_data.py` — Generates 349,915 synthetic banking events for 100,000 unique customers
* `process_journeys.py` — Sessionizes data and outputs `sankey_links.csv`, `dropoff_summary.csv`, and `time_to_conversion.csv`
* `plotly_dashboard.py` — Builds the interactive Plotly HTML dashboard (`customer_journey_plotly.html`)
* `d3_sankey.py` — Builds the cycle-free step-by-step D3.js Sankey visualization (`d3_sankey.html`)

## How to Run Locally
1. Install dependencies:
   ```bash
   pip install pandas numpy plotly
2.Run scripts in order:
  python generate_data.py
  python process_journeys.py
  python plotly_dashboard.py
  python d3_sankey.py
  
3.Open customer_journey_plotly.html or d3_sankey.html in any web browser.
