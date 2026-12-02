from __future__ import annotations

import io
import re
from typing import Iterable

import pandas as pd


COLUMN_ALIASES = {
    "date": ("date", "order_date", "sale_date", "transaction_date", "invoice_date", "created_at", "month"),
    "revenue": (
        "revenue", "total_revenue", "sales", "total_sales", "sales_amount",
        "net_sales", "gross_sales", "total", "amount", "order_amount",
        "order_total", "transaction_amount", "line_total", "total_amount",
    ),
    "order": ("order_id", "order", "transaction_id", "invoice_id", "sale_id"),
    "product": ("product", "product_name", "item", "item_name", "sku"),
    "customer": ("customer_id", "customer", "client_id", "client"),
    "segment": ("segment", "customer_segment", "segment_name", "category"),
    "quantity": ("quantity", "qty", "units", "units_sold"),
    "cost": ("cost", "cost_amount", "cogs", "cost_of_goods"),
    "profit": ("profit", "gross_profit", "margin_amount"),
    "pipeline": ("pipeline_stage", "stage", "deal_stage", "status"),
    "won": ("won", "is_won", "converted", "closed_won"),
}


def normalize_columns(columns: Iterable[str]) -> dict[str, str]:
    normalized_to_original: dict[str, str] = {}
    for original in columns:
        normalized = re.sub(r"[^a-z0-9]+", "_", str(original).strip().lower()).strip("_")
        normalized = re.sub(r"_+", "_", normalized)
        normalized_to_original[normalized] = str(original)

    resolved: dict[str, str] = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized_to_original:
                resolved[canonical] = normalized_to_original[alias]
                break

    # Accept clearly labelled variants such as "Revenue (EUR)" or "Total Sales USD".
    if "revenue" not in resolved:
        for normalized, original in normalized_to_original.items():
            tokens = set(normalized.split("_"))
            if tokens.intersection({"revenue", "sales"}) or (
                "amount" in tokens and tokens.intersection({"order", "transaction", "total"})
            ):
                resolved["revenue"] = original
                break

    return resolved


def read_sales_dataset(content: bytes, filename: str) -> pd.DataFrame:
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix == "csv":
        # utf-8-sig safely removes Excel's UTF-8 BOM; delimiter inference handles
        # comma, semicolon, and tab-separated exports.
        try:
            return pd.read_csv(io.BytesIO(content), encoding="utf-8-sig", sep=None, engine="python", skipinitialspace=True)
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(content), encoding="latin-1", sep=None, engine="python", skipinitialspace=True)
    if suffix in {"xlsx", "xls"}:
        return pd.read_excel(io.BytesIO(content), engine="openpyxl" if suffix == "xlsx" else None)
    raise ValueError("Unsupported file type. Upload a CSV or Excel .xlsx/.xls file.")


def analyze_sales(df: pd.DataFrame) -> dict:
    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    resolved = normalize_columns(df.columns)
    if "revenue" not in resolved:
        found = ", ".join(str(column) for column in df.columns)
        raise ValueError(
            "Revenue column not found. Use a header such as revenue, total_revenue, "
            "sales, total_sales, sales_amount, amount, or order_amount. "
            f"Columns detected in your file: {found or '(none)'}."
        )

    revenue_col = resolved["revenue"]
    revenue = pd.to_numeric(
        df[revenue_col].astype("string").str.replace(r"[$€£,]", "", regex=True).str.strip(),
        errors="coerce",
    )
    valid_revenue = revenue.notna()
    clean = df.loc[valid_revenue].copy()
    clean["__revenue"] = revenue.loc[valid_revenue]

    if clean.empty:
        raise ValueError(
            f"Revenue column '{revenue_col}' was found, but it contains no numeric values."
        )

    total_revenue = float(clean["__revenue"].sum())

    order_count = 0
    if "order" in resolved:
        order_count = int(clean[resolved["order"]].dropna().nunique())
    else:
        order_count = int(len(clean))

    average_order_value = total_revenue / order_count if order_count else 0.0

    monthly_trends: list[dict] = []
    revenue_growth = None
    forecast = {"available": False, "label": "Estimate unavailable", "reason": "A date column is required."}

    if "date" in resolved:
        dates = pd.to_datetime(clean[resolved["date"]], errors="coerce")
        dated = clean.assign(__date=dates).dropna(subset=["__date"])
        if not dated.empty:
            dated["__month"] = dated["__date"].dt.to_period("M").astype(str)
            grouped = dated.groupby("__month", sort=True)["__revenue"].sum()
            monthly_trends = [
                {"month": str(month), "revenue": float(amount)}
                for month, amount in grouped.items()
            ]
            if len(grouped) >= 2:
                previous = float(grouped.iloc[-2])
                latest = float(grouped.iloc[-1])
                revenue_growth = ((latest - previous) / abs(previous) * 100) if previous else None

            if len(grouped) >= 3:
                x = list(range(len(grouped)))
                y = [float(value) for value in grouped.values]
                if len(set(y)) == 1:
                    next_value = y[-1]
                else:
                    x_mean = sum(x) / len(x)
                    y_mean = sum(y) / len(y)
                    denominator = sum((item - x_mean) ** 2 for item in x)
                    slope = sum((item - x_mean) * (value - y_mean) for item, value in zip(x, y)) / denominator
                    next_value = y_mean + slope * (len(x) - x_mean)
                forecast = {
                    "available": True,
                    "label": "Estimate",
                    "method": "Simple linear trend over available monthly revenue",
                    "next_month_revenue": round(max(0.0, float(next_value)), 2),
                    "historical_months": len(grouped),
                }
            else:
                forecast = {
                    "available": False,
                    "label": "Estimate unavailable",
                    "reason": "At least 3 dated months of historical revenue are required.",
                    "historical_months": len(grouped),
                }

    top_products: list[dict] = []
    if "product" in resolved:
        products = clean.groupby(resolved["product"], dropna=True)["__revenue"].sum().sort_values(ascending=False)
        top_products = [
            {"product": str(product), "revenue": float(amount)}
            for product, amount in products.head(10).items()
        ]

    customer_segments: list[dict] = []
    if "segment" in resolved:
        segments = clean.groupby(resolved["segment"], dropna=True)["__revenue"].sum().sort_values(ascending=False)
        customer_segments = [
            {"segment": str(segment), "revenue": float(amount)}
            for segment, amount in segments.items()
        ]

    conversion: dict | None = None
    if "pipeline" in resolved:
        pipeline = clean[resolved["pipeline"]].astype("string").str.strip().str.lower()
        if "won" in resolved:
            won_values = clean[resolved["won"]]
            won_count = int(won_values.astype("string").str.lower().isin({"true", "1", "yes", "won", "closed won"}).sum())
        else:
            won_count = int(pipeline.isin({"won", "closed won", "converted"}).sum())
        opportunity_count = int(pipeline.notna().sum())
        conversion = {
            "available": opportunity_count > 0,
            "won": won_count,
            "opportunities": opportunity_count,
            "conversion_rate": round(won_count / opportunity_count * 100, 2) if opportunity_count else None,
        }

    profit_metrics: dict = {}
    if "profit" in resolved:
        profit = pd.to_numeric(clean[resolved["profit"]], errors="coerce")
        profit_metrics["profit"] = float(profit.fillna(0).sum())
    elif "cost" in resolved:
        cost = pd.to_numeric(clean[resolved["cost"]], errors="coerce")
        profit_metrics["profit"] = float((clean["__revenue"] - cost.fillna(0)).sum())

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": order_count,
        "average_order_value": round(average_order_value, 2),
        "revenue_growth_percent": None if revenue_growth is None else round(revenue_growth, 2),
        "monthly_sales_trends": monthly_trends,
        "top_selling_products": top_products,
        "customer_segments": customer_segments,
        "sales_conversion": conversion,
        "profit_metrics": profit_metrics,
        "forecast": forecast,
        "data_quality": {
            "input_rows": int(len(df)),
            "analyzed_rows": int(len(clean)),
            "rows_with_invalid_revenue": int(revenue.isna().sum()),
            "resolved_columns": resolved,
        },
    }
