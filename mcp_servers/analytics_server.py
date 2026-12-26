from datetime import datetime

from pydantic import Field
from typing import Annotated

from pathlib import Path

import pandas as pd
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


mcp = MCPServer("Enterprise Analytics")

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "sales.csv"
)


def load_data() -> pd.DataFrame:
    """Load the sales dataset."""

    try:
        return pd.read_csv(DATA_PATH)

    except FileNotFoundError:
        raise ToolError(
            "Sales data is unavailable. "
            "Please restore the dataset and try again."
        ) from None


@mcp.tool()
def calculate_total_revenue() -> float:
    """Calculate the total revenue across all sales records."""

    df = load_data()

    return float(df["revenue"].sum())


@mcp.tool()
def calculate_average_revenue() -> float:
    """Calculate the average revenue per sales record."""

    df = load_data()

    return float(df["revenue"].mean())


@mcp.tool()
def revenue_by_department() -> dict[str, float]:
    """Calculate total revenue grouped by department."""

    df = load_data()

    result = df.groupby("department")["revenue"].sum()

    return {
        str(department): float(revenue)
        for department, revenue in result.items()
    }


@mcp.tool()
def revenue_for_department(department: str) -> float:
    """Calculate total revenue for a specified department."""

    df = load_data()

    filtered_df = df[df["department"] == department]

    if filtered_df.empty:
        raise ToolError(
            f"Department '{department}' was not found."
        )

    return float(filtered_df["revenue"].sum())

@mcp.tool()
def filter_sales_by_date(
    start_date: str,
    end_date: str
) -> list[dict]:
    """Retrieve sales records between two dates, inclusive.
    Dates must use YYYY-MM-DD format.
    """

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise ToolError(
            "Dates must use YYYY-MM-DD format."
        ) from None

    if start > end:
        raise ToolError(
            "Start date must not be after end date."
        )

    df = load_data()

    dates = pd.to_datetime(df["date"])

    filtered = df[
        (dates >= start) & (dates <= end)
    ]

    return filtered.to_dict(orient="records")

@mcp.tool()
def revenue_by_product() -> dict[str, float]:
    """Calculate total revenue grouped by product."""

    df = load_data()

    result = df.groupby("product")["revenue"].sum()

    return {
        str(product): float(revenue)
        for product, revenue in result.items()
    }

@mcp.tool()
def top_selling_products(
    n: Annotated[int, Field(ge=1, le=100)] = 3
) -> list[dict]:
    """Return the top N products ranked by total revenue."""

    df = load_data()

    result = (
        df.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
    )

    return result.to_dict(orient="records")

@mcp.tool()
def compare_monthly_revenue(
    month_a: str,
    month_b: str
) -> dict:
    """Compare revenue between two months.
    Months must use YYYY-MM format.
    """

    try:
        period_a = datetime.strptime(
            month_a, "%Y-%m"
        ).strftime("%Y-%m")

        period_b = datetime.strptime(
            month_b, "%Y-%m"
        ).strftime("%Y-%m")

    except ValueError:
        raise ToolError(
            "Months must use YYYY-MM format."
        ) from None

    df = load_data()

    months = pd.to_datetime(
        df["date"]
    ).dt.strftime("%Y-%m")

    records_a = df[months == period_a]
    records_b = df[months == period_b]

    if records_a.empty or records_b.empty:
        raise ToolError(
            "Sales records are unavailable for "
            "one or both requested months."
        )

    revenue_a = float(records_a["revenue"].sum())
    revenue_b = float(records_b["revenue"].sum())

    difference = revenue_b - revenue_a

    percent_change = (
        difference / revenue_a * 100
        if revenue_a != 0
        else None
    )

    return {
        "month_a": period_a,
        "revenue_a": revenue_a,
        "month_b": period_b,
        "revenue_b": revenue_b,
        "difference": difference,
        "percent_change": (
            round(percent_change, 2)
            if percent_change is not None
            else None
        )
    }

@mcp.tool()
def summarize_sales() -> dict:
    """Return descriptive statistics for sales revenue."""

    df = load_data()

    if df.empty:
        raise ToolError("The sales dataset is empty.")

    revenue = df["revenue"]

    return {
        "total_records": int(len(df)),
        "total_revenue": float(revenue.sum()),
        "average_revenue": float(revenue.mean()),
        "median_revenue": float(revenue.median()),
        "minimum_revenue": float(revenue.min()),
        "maximum_revenue": float(revenue.max())
    }

if __name__ == "__main__":
    mcp.run()