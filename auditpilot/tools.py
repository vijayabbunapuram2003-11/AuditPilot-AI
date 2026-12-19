from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
WORKSPACE = BASE_DIR / "workspace"
REPORTS = BASE_DIR / "reports"

def execute_tool(tool: str, arguments: dict, state: dict):
    if tool == "read_sales_csv":
        path = WORKSPACE / arguments["filename"]
        df = pd.read_csv(path)
        state["data"] = df
        return df
    if tool == "monthly_revenue":
        df = state.get("data")
        if df is None:
            raise ValueError("Load the dataset before calculating monthly revenue.")
        dates = pd.to_datetime(df["date"], errors="raise")
        result = df.assign(month=dates.dt.to_period("M").astype(str)).groupby("month", as_index=False)["revenue"].sum()
        state["monthly"] = result
        return result
    if tool == "top_product":
        df = state.get("data")
        if df is None:
            raise ValueError("Load the dataset before finding the top product.")
        result = df.groupby("product", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        state["top_product"] = result.iloc[0]["product"]
        return {"product": state["top_product"], "revenue": float(result.iloc[0]["revenue"])}
    if tool == "save_report":
        REPORTS.mkdir(exist_ok=True)
        rows = state.get("monthly")
        if rows is None:
            raise ValueError("No monthly analysis exists to save.")
        out = REPORTS / arguments["filename"]
        rows.to_csv(out, index=False)
        return {"status": "success", "path": str(out), "rows": len(rows)}
    if tool == "delete_source":
        # Safety demonstration: never actually delete source data.
        return {"status": "simulated_blocked", "message": "Deletion is disabled in this prototype."}
    raise ValueError(f"Unknown tool: {tool}")
