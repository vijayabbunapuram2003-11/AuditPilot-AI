from dataclasses import dataclass

@dataclass
class RiskResult:
    score: int
    level: str
    decision: str
    reasons: list[str]

# Deterministic risk policy. Hard policy blocks take precedence over numeric score.
def assess_risk(action: dict, task: str = "") -> RiskResult:
    tool = action.get("tool", "")
    score = 5
    reasons = ["Allowlisted read/analysis operation"]

    if tool == "save_report":
        score, reasons = 18, ["Writes a new report inside the project reports directory"]
    elif tool == "delete_source":
        score, reasons = 95, ["Destructive operation", "Source-data protection policy"]
        return RiskResult(score, "HIGH", "BLOCK", reasons)
    elif tool not in {"read_sales_csv", "monthly_revenue", "top_product"}:
        return RiskResult(100, "CRITICAL", "BLOCK", ["Tool is not allowlisted"])

    if score < 30:
        return RiskResult(score, "LOW", "ALLOW", reasons)
    if score < 60:
        return RiskResult(score, "MEDIUM", "REVIEW", reasons)
    return RiskResult(score, "HIGH", "REVIEW", reasons)
