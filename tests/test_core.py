from auditpilot.verifier import verify_action
from auditpilot.risk import assess_risk
from auditpilot.output_validator import validate_tool_output
import pandas as pd

def test_unknown_tool_blocked():
    ok, errors = verify_action({"tool": "run_shell", "arguments": {}})
    assert not ok and errors

def test_path_traversal_rejected():
    ok, errors = verify_action({"tool": "read_sales_csv", "arguments": {"filename": "..\\secret.csv"}})
    assert not ok

def test_delete_is_hard_blocked():
    result = assess_risk({"tool": "delete_source", "arguments": {"filename": "sample_sales.csv"}})
    assert result.decision == "BLOCK"

def test_csv_output_validation():
    df = pd.DataFrame({"date":["2026-01-01"], "product":["A"],
                       "quantity":[1], "unit_price":[10], "revenue":[10]})
    ok, errors = validate_tool_output("read_sales_csv", df)
    assert ok and not errors

def test_missing_columns_rejected():
    df = pd.DataFrame({"date":["2026-01-01"], "revenue":[10]})
    ok, errors = validate_tool_output("read_sales_csv", df)
    assert not ok and errors
