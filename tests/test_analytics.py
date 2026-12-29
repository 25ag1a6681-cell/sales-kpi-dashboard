import pandas as pd
import pytest

from analytics import normalize_sales_data


def test_normalizes_superstore_columns_and_discards_invalid_rows():
    source = pd.DataFrame(
        {
            "Order Date": ["2024-01-03", "not a date"],
            "Sales": ["125.50", "40"],
            "Order ID": ["A-1", "A-2"],
            "Profit": ["25", "5"],
        }
    )

    result = normalize_sales_data(source)

    assert len(result) == 1
    assert result.iloc[0]["Sales"] == 125.5
    assert result.iloc[0]["Order Date"] == pd.Timestamp("2024-01-03")


def test_accepts_common_alternative_headers_without_optional_profit():
    source = pd.DataFrame(
        {"Date": ["2024-02-01"], "Revenue": [75], "Region": ["West"]}
    )

    result = normalize_sales_data(source)

    assert result.loc[0, "Sales"] == 75
    assert result.loc[0, "Region"] == "West"
    assert "Profit" not in result.columns


def test_reports_missing_required_columns():
    with pytest.raises(ValueError, match="Order Date and Sales"):
        normalize_sales_data(pd.DataFrame({"Product": ["Desk"]}))


def test_reports_when_no_rows_have_valid_date_and_sales():
    source = pd.DataFrame({"Date": ["invalid"], "Sales": ["not numeric"]})

    with pytest.raises(ValueError, match="No usable rows"):
        normalize_sales_data(source)
