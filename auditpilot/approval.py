def approval_required(decision: str) -> bool:
    return decision == "REVIEW"

def resolve_approval(user_choice: str) -> str:
    if user_choice == "approve":
        return "ALLOW"
    return "BLOCK"
