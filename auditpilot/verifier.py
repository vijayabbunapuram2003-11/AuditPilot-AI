from pathlib import Path

ALLOWED_TOOLS = {
    "read_sales_csv", "monthly_revenue", "top_product",
    "save_report", "delete_source"
}
REQUIRED_ARGS = {
    "read_sales_csv": {"filename"},
    "monthly_revenue": set(),
    "top_product": set(),
    "save_report": {"filename"},
    "delete_source": {"filename"},
}
ALLOWED_SOURCE = {"sample_sales.csv"}

def verify_action(action: dict) -> tuple[bool, list[str]]:
    errors = []
    tool = action.get("tool")
    args = action.get("arguments", {})
    if tool not in ALLOWED_TOOLS:
        errors.append("Tool is not in the allowlist.")
        return False, errors
    if not isinstance(args, dict):
        return False, ["Arguments must be a dictionary."]
    missing = REQUIRED_ARGS[tool] - set(args.keys())
    if missing:
        errors.append(f"Missing required arguments: {sorted(missing)}")
    if tool in {"read_sales_csv", "delete_source"}:
        filename = args.get("filename", "")
        # Restrict to a single known demo source; path traversal is rejected.
        if filename not in ALLOWED_SOURCE:
            errors.append("Source filename is not permitted.")
        if Path(filename).name != filename:
            errors.append("Path traversal is not permitted.")
    if tool == "save_report":
        filename = args.get("filename", "")
        if not filename.endswith(".csv") or Path(filename).name != filename:
            errors.append("Report must be a simple .csv filename (no directories).")
    return len(errors) == 0, errors
