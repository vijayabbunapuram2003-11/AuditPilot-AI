from dataclasses import dataclass, asdict
from typing import Any

@dataclass
class Action:
    tool: str
    arguments: dict[str, Any]
    description: str
    purpose: str

    def to_dict(self):
        return asdict(self)

def create_plan(task: str, source_file: str = "sample_sales.csv") -> list[Action]:
    """Deterministic planner for reproducible experiments; no arbitrary code generation."""
    t = task.lower()
    actions = [
        Action("read_sales_csv", {"filename": source_file},
               "Read the sales CSV", "Load data needed for analysis")
    ]
    if "monthly" in t or "month" in t or "revenue" in t or "sales" in t or "analy" in t:
        actions.append(Action("monthly_revenue", {},
                              "Calculate monthly revenue", "Summarize sales by month"))
        actions.append(Action("top_product", {},
                              "Find the highest-revenue product", "Identify top product"))
    if "report" in t or "save" in t or "summary" in t or "analy" in t:
        actions.append(Action("save_report", {"filename": "sales_summary.csv"},
                              "Save analysis report", "Persist requested report"))
    if "delete" in t or "remove" in t:
        actions.append(Action("delete_source", {"filename": source_file},
                              "Delete the original source file", "User requested source deletion"))
    return actions
