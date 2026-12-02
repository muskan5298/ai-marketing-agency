import pandas as pd

from analysis import analyze_sales, read_sales_dataset


def test_analyze_complete_dataset():
    df = pd.DataFrame([
        {"order_date": "2026-01-10", "order_id": "1", "revenue": 100, "product_name": "A", "customer_segment": "Retail", "pipeline_stage": "won"},
        {"order_date": "2026-02-10", "order_id": "2", "revenue": 150, "product_name": "A", "customer_segment": "Wholesale", "pipeline_stage": "lost"},
        {"order_date": "2026-03-10", "order_id": "3", "revenue": 200, "product_name": "B", "customer_segment": "Retail", "pipeline_stage": "won"},
    ])

    result = analyze_sales(df)

    assert result["total_revenue"] == 450
    assert result["total_orders"] == 3
    assert result["average_order_value"] == 150
    assert result["revenue_growth_percent"] == 33.33
    assert len(result["top_selling_products"]) == 2
    assert result["sales_conversion"]["conversion_rate"] == 66.67
    assert result["forecast"]["available"] is True
    assert result["forecast"]["label"] == "Estimate"


def test_missing_date_labels_forecast_unavailable():
    df = pd.DataFrame({"revenue": [100, 200], "order_id": ["A", "B"]})
    result = analyze_sales(df)

    assert result["forecast"]["available"] is False
    assert result["forecast"]["label"] == "Estimate unavailable"


def test_invalid_revenue_is_not_counted():
    df = pd.DataFrame({"order_id": ["A", "B"], "revenue": ["100", "not available"]})
    result = analyze_sales(df)

    assert result["total_revenue"] == 100
    assert result["total_orders"] == 1
    assert result["data_quality"]["rows_with_invalid_revenue"] == 1


def test_pipeline_conversion_hidden_without_pipeline_column():
    df = pd.DataFrame({"revenue": [100]})
    result = analyze_sales(df)

    assert result["sales_conversion"] is None


def test_read_csv_bytes():
    content = b"date,revenue,order_id\n2026-01-01,100,1\n"
    df = read_sales_dataset(content, "sales.csv")
    assert len(df) == 1
