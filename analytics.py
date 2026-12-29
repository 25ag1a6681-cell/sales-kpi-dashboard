from __future__ import annotations

import re

import pandas as pd


ALIASES = {
    "date": "Order Date",
    "order date": "Order Date",
    "sales date": "Order Date",
    "revenue date": "Order Date",
    "sales": "Sales",
    "revenue": "Sales",
    "total sales": "Sales",
    "sales amount": "Sales",
    "profit": "Profit",
    "net profit": "Profit",
    "quantity": "Quantity",
    "units": "Quantity",
    "order id": "Order ID",
    "order number": "Order ID",
    "transaction id": "Order ID",
    "invoice id": "Order ID",
    "region": "Region",
    "category": "Category",
    "sub category": "Sub-Category",
    "product name": "Product Name",
}


def _normalized_header(header: object) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(header).strip().lower()).strip()


def normalize_sales_data(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        raise ValueError("The CSV has no rows. Upload a sales dataset with data.")

    rename_map = {
        column: ALIASES[normalized]
        for column in frame.columns
        if (normalized := _normalized_header(column)) in ALIASES
    }
    data = frame.rename(columns=rename_map).copy()

    missing = [column for column in ("Order Date", "Sales") if column not in data]
    if missing:
        expected = " and ".join(missing)
        raise ValueError(
            f"Missing required column: {expected}. Include an order date and a "
            "numeric sales or revenue column."
        )

    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    data["Sales"] = pd.to_numeric(data["Sales"], errors="coerce")
    data = data.dropna(subset=["Order Date", "Sales"]).copy()
    if data.empty:
        raise ValueError(
            "No usable rows found. Check that the order date and sales columns "
            "contain valid values."
        )

    for column in ("Profit", "Quantity"):
        if column in data:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    return data
