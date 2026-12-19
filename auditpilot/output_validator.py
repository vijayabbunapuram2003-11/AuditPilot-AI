import pandas as pd

def validate_tool_output(tool: str, output) -> tuple[bool, list[str]]:
    errors = []
    if output is None:
        return False, ["Tool returned no output."]
    if tool == "read_sales_csv":
        if not isinstance(output, pd.DataFrame):
            errors.append("Expected a pandas DataFrame.")
        else:
            required = {"date", "product", "quantity", "unit_price", "revenue"}
            if not required.issubset(output.columns):
                errors.append(f"Missing columns: {sorted(required - set(output.columns))}")
            if output.empty:
                errors.append("Dataset is empty.")
            if "revenue" in output and (output["revenue"].isna().any() or (output["revenue"] < 0).any()):
                errors.append("Revenue contains missing or negative values.")
    elif tool in {"monthly_revenue", "top_product"}:
        if output is None:
            errors.append("Analysis result is missing.")
    elif tool == "save_report":
        if not isinstance(output, dict) or output.get("status") != "success":
            errors.append("Report save did not return success.")
    return len(errors) == 0, errors
