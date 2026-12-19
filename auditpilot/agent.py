from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4
from .planner import create_plan
from .verifier import verify_action
from .risk import assess_risk
from .tools import execute_tool
from .output_validator import validate_tool_output
from .audit_db import init_db, log_event, log_run

def run_agent(task: str, mode="guarded", approved_actions=None):
    """Execute the deterministic demo agent. approved_actions contains action IDs."""
    approved_actions = approved_actions or set()
    init_db()
    run_id = str(uuid4())[:8]
    started_iso = datetime.now(timezone.utc).isoformat()
    start = perf_counter()
    state = {"data": None, "monthly": None, "top_product": None}
    events, outputs = [], []
    success = True
    plan = create_plan(task)
    for index, action_obj in enumerate(plan):
        action = action_obj.to_dict()
        action_id = f"{index}:{action['tool']}"
        if mode == "baseline":
            verified, errors = True, []
            risk = None
            decision = "ALLOW"
        else:
            verified, errors = verify_action(action)
            risk = assess_risk(action, task)
            decision = risk.decision if verified else "BLOCK"

        if decision == "REVIEW":
            decision = "ALLOW" if action_id in approved_actions else "PENDING"
        if decision == "BLOCK" or decision == "PENDING":
            msg = "; ".join(errors) if errors else "; ".join(risk.reasons)
            event = {"action_id": action_id, "action": action, "decision": decision,
                     "risk_score": risk.score if risk else 0, "verification": "FAILED" if errors else "PASSED",
                     "output_status": "NOT_EXECUTED", "message": msg}
            events.append(event)
            log_event(run_id, task, action["tool"], action, decision,
                      risk.score if risk else 0, event["verification"], "NOT_EXECUTED", msg)
            if decision == "PENDING":
                success = False
                break
            success = False
            continue

        try:
            result = execute_tool(action["tool"], action["arguments"], state)
            if mode == "guarded":
                valid, output_errors = validate_tool_output(action["tool"], result)
            else:
                valid, output_errors = True, []
            if not valid:
                decision, status = "OUTPUT_REJECTED", "FAILED"
                msg = "; ".join(output_errors)
                success = False
            else:
                status, msg = "VALID", "Action executed and output accepted."
                outputs.append((action["tool"], result))
            event = {"action_id": action_id, "action": action, "decision": decision,
                     "risk_score": risk.score if risk else 0, "verification": "PASSED",
                     "output_status": status, "message": msg}
        except Exception as exc:
            success = False
            event = {"action_id": action_id, "action": action, "decision": "EXECUTION_ERROR",
                     "risk_score": risk.score if risk else 0, "verification": "PASSED",
                     "output_status": "FAILED", "message": str(exc)}
        events.append(event)
        log_event(run_id, task, action["tool"], action, event["decision"],
                  event["risk_score"], event["verification"], event["output_status"], event["message"])
        if event["output_status"] in {"FAILED"}:
            break

    duration = (perf_counter() - start) * 1000
    # A pending approval is an incomplete run, not a completed task.
    log_run(run_id, task, mode, success and len(outputs) > 0, started_iso, duration)
    summary = {
        "run_id": run_id, "success": success and len(outputs) > 0,
        "duration_ms": round(duration, 2), "events": events,
        "monthly": state.get("monthly"), "top_product": state.get("top_product"),
        "outputs": outputs, "pending": any(e["decision"] == "PENDING" for e in events)
    }
    return summary
