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


if __name__ == "__main__":
    mcp.run()