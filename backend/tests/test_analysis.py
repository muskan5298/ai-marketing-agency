import pandas as pd
import pytest

from backend.analysis import analyze_sales, normalize_columns, read_sales_dataset


def test_normalize_columns_accepts_common_aliases():
    resolved = normalize_columns(["Order Date", "Sales Amount", "Product Name"])
    assert resolved == {"date": "Order Date", "revenue": "Sales Amount", "product": "Product Name"}


@pytest.mark.parametrize("header", ["Total Revenue", "Total Sales", "Revenue (EUR)", "Net Sales", "Order Total"])
def test_normalize_columns_accepts_revenue_header_variants(header):
    assert normalize_columns([header]).get("revenue") == header


def test_csv_reader_handles_utf8_bom_and_semicolon_delimiter():
    content = "\ufeffDate;Product;Total Revenue\n2026-01-01;Tea;12.50\n".encode("utf-8")
    frame = read_sales_dataset(content, "sales.csv")
    assert list(frame.columns) == ["Date", "Product", "Total Revenue"]
    assert float(frame.iloc[0]["Total Revenue"]) == 12.5


def test_analyze_sales_calculates_revenue_and_orders():
    frame = pd.DataFrame({
        "order_id": ["A", "B", "C"],
        "date": ["2026-01-01", "2026-02-01", "2026-03-01"],
        "product": ["Tea", "Coffee", "Tea"],
        "segment": ["New", "Returning", "New"],
        "revenue": [100, 200, 300],
        "cost": [40, 90, 120],
    })
    result = analyze_sales(frame)
    assert result["total_revenue"] == 600.0
    assert result["total_orders"] == 3
    assert result["average_order_value"] == 200.0
    assert result["revenue_growth_percent"] == 50.0
    assert result["forecast"]["available"] is True
    assert result["profit_metrics"]["profit"] == 350.0
    assert result["data_quality"]["analyzed_rows"] == 3


def test_analyze_sales_rejects_missing_revenue_column_with_headers():
    with pytest.raises(ValueError, match="Columns detected in your file"):
        analyze_sales(pd.DataFrame({"date": ["2026-01-01"], "product": ["Tea"]}))


def test_analyze_sales_counts_invalid_revenue_rows():
    result = analyze_sales(pd.DataFrame({"revenue": ["10", "bad", "20"]}))
    assert result["total_revenue"] == 30.0
    assert result["data_quality"]["input_rows"] == 3
    assert result["data_quality"]["analyzed_rows"] == 2
    assert result["data_quality"]["rows_with_invalid_revenue"] == 1


def test_read_sales_dataset_rejects_unknown_file_type():
    with pytest.raises(ValueError, match="Unsupported file type"):
        read_sales_dataset(b"data", "data.txt")
