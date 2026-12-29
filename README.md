# Sales KPI Dashboard

A responsive Streamlit dashboard for exploring revenue, order volume, average order value, profit, and product performance from a sales CSV.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens with clearly labeled demo data so you can try the dashboard immediately.

## Load the Kaggle dataset

This project is set up for Kaggle's [Sample Superstore dataset](https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting).

1. Download the dataset from Kaggle (sign in if prompted) and extract its CSV file.
2. In the app sidebar, choose **Upload a Kaggle sales CSV** and select that file.
3. The dashboard recognizes the standard `Order Date`, `Sales`, `Profit`, `Order ID`, `Region`, `Category`, `Quantity`, and `Product Name` columns. Profit and other optional columns can be absent.

Alternatively, with the Kaggle CLI installed and configured, download it into `data`:

```powershell
kaggle datasets download -d rohitsahoo/sales-forecasting -p data --unzip
```

The dataset is not bundled in this repository. Use the Kaggle page for its current license and attribution terms before redistributing its data.

## Checks

```powershell
pytest
```
