import asyncio

import pandas as pd
import pytest

from mcp import Client
from mcp_servers import analytics_server
from mcp.server.mcpserver.exceptions import ToolError

@pytest.fixture
def sample_data(tmp_path, monkeypatch):
    """Create an isolated synthetic sales dataset for testing."""

    df = pd.DataFrame({
        "date": [
            "2026-01-05",
            "2026-01-12",
            "2026-02-03",
            "2026-02-14",
            "2026-03-01",
            "2026-03-15"
        ],
        "department": [
            "Sales",
            "Marketing",
            "Sales",
            "Marketing",
            "Sales",
            "Operations"
        ],
        "product": [
            "Product A",
            "Product B",
            "Product A",
            "Product C",
            "Product B",
            "Product C"
        ],
        "revenue": [
            1200,
            850,
            1500,
            600,
            2100,
            950
        ]
    })

    file_path = tmp_path / "sales.csv"

    df.to_csv(file_path, index=False)

    monkeypatch.setattr(
        analytics_server,
        "DATA_PATH",
        file_path
    )

    return file_path


# ======================================
# UNIT TESTS
# ======================================

def test_total_revenue(sample_data):
    """Verify the total revenue calculation."""

    result = analytics_server.calculate_total_revenue()

    assert result == 7200.0


def test_average_revenue(sample_data):
    """Verify the average revenue calculation."""

    result = analytics_server.calculate_average_revenue()

    assert result == pytest.approx(1200.0)


def test_revenue_by_department(sample_data):
    """Verify revenue aggregation by department."""

    result = analytics_server.revenue_by_department()

    expected = {
        "Sales": 4800.0,
        "Marketing": 1450.0,
        "Operations": 950.0
    }

    assert result == expected


# ======================================
# MCP INTEGRATION TESTS
# ======================================

def test_valid_tool_arguments(sample_data):
    """Verify that a valid MCP tool call succeeds."""

    async def run_test():

        async with Client(analytics_server.mcp) as client:

            result = await client.call_tool(
                "revenue_for_department",
                {"department": "Sales"}
            )

            assert not result.is_error

    asyncio.run(run_test())


@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {"department": ["Sales", "Marketing"]}
    ]
)
def test_invalid_tool_arguments(sample_data, arguments):
    """Verify that invalid MCP tool arguments are rejected."""

    async def run_test():

        async with Client(analytics_server.mcp) as client:

            result = await client.call_tool(
                "revenue_for_department",
                arguments
            )

            assert result.is_error

    asyncio.run(run_test())


def test_missing_data_recovery(sample_data, monkeypatch):
    """Verify that the server recovers from missing data."""

    missing_path = sample_data.parent / "missing.csv"

    monkeypatch.setattr(
        analytics_server,
        "DATA_PATH",
        missing_path
    )

    async def run_test():

        async with Client(analytics_server.mcp) as client:

            # First call should return a recoverable error.
            failed_result = await client.call_tool(
                "calculate_total_revenue",
                {}
            )

            assert failed_result.is_error

            assert "Sales data is unavailable" in str(
                failed_result.content
            )

            # Restore the correct dataset.
            monkeypatch.setattr(
                analytics_server,
                "DATA_PATH",
                sample_data
            )

            # Verify that the same client can call the tool again.
            recovered_result = await client.call_tool(
                "calculate_total_revenue",
                {}
            )

            assert not recovered_result.is_error

    asyncio.run(run_test())

def test_filter_sales_by_date(sample_data):

    result = analytics_server.filter_sales_by_date(
        "2026-01-01",
        "2026-02-28"
    )

    assert len(result) == 4


def test_revenue_by_product(sample_data):

    result = analytics_server.revenue_by_product()

    assert result == {
        "Product A": 2700.0,
        "Product B": 2950.0,
        "Product C": 1550.0
    }


def test_top_selling_products(sample_data):

    result = analytics_server.top_selling_products(1)

    assert len(result) == 1
    assert result[0]["product"] == "Product B"
    assert result[0]["revenue"] == 2950.0


def test_compare_monthly_revenue(sample_data):

    result = analytics_server.compare_monthly_revenue(
        "2026-01",
        "2026-02"
    )

    assert result["revenue_a"] == 2050.0
    assert result["revenue_b"] == 2100.0
    assert result["difference"] == 50.0


def test_summarize_sales(sample_data):

    result = analytics_server.summarize_sales()

    assert result["total_records"] == 6
    assert result["total_revenue"] == 7200.0
    assert result["average_revenue"] == 1200.0

def test_invalid_date_range(sample_data):

    with pytest.raises(ToolError):

        analytics_server.filter_sales_by_date(
            "2026-03-01",
            "2026-01-01"
        )


def test_missing_month(sample_data):

    with pytest.raises(ToolError):

        analytics_server.compare_monthly_revenue(
            "2026-01",
            "2026-12"
        )