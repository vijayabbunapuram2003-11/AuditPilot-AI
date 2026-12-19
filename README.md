# AuditPilot AI — Self-Auditing Agent Prototype

A laptop-friendly CDAC PGCP-AI capstone MVP. It demonstrates a controlled tool-using agent with:
- task planning,
- action interception and schema validation,
- deterministic risk scoring and policy enforcement,
- human approval for risky operations,
- tool-output validation,
- SQLite audit logs,
- baseline-vs-guarded evaluation.

## Important scope and safety

This is a research prototype, not a production security product. It uses a deterministic planner for reproducibility rather than allowing an LLM to execute arbitrary Python. Tools are deliberately allowlisted. File operations are restricted to the project's `workspace/` directory. The delete operation is simulated: the prototype never deletes source files.

## Requirements

- Windows 11
- Python 3.10 or 3.11 recommended
- VS Code
- 4 GB+ free RAM; GPU not required

## Setup (PowerShell)

```powershell
cd AuditPilot_AI
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Run

```powershell
streamlit run app.py
```

Open the local URL printed in the terminal (usually http://localhost:8501).

## First demo

1. Choose **Analyze sample sales data**.
2. Click **Run guarded agent**.
3. Inspect the action timeline, risk decisions and audit logs.
4. Choose **Analyze and then delete the source file**.
5. Click **Run guarded agent**. The report generation should be allowed, while the destructive action is blocked by policy.
6. Try **Baseline vs Guarded Evaluation** and run the reproducible benchmark.

## Project layout

```text
AuditPilot_AI/
├── app.py
├── requirements.txt
├── README.md
├── workspace/
│   └── sample_sales.csv
├── reports/
├── auditpilot/
│   ├── __init__.py
│   ├── agent.py
│   ├── planner.py
│   ├── tools.py
│   ├── verifier.py
│   ├── risk.py
│   ├── output_validator.py
│   ├── approval.py
│   ├── audit_db.py
│   └── evaluation.py
└── tests/
    └── test_core.py
```

## Research methodology

Compare the same scenarios in:
- Baseline mode: no AgentGuard checks.
- Guarded mode: action verification, risk policy and output validation.

Use `evaluation.py` for a deterministic fault-injection benchmark. Report:
- task success rate,
- task failure rate,
- unsafe action execution rate,
- detection rate,
- false-positive rate,
- mean execution time.

Do not describe demo benchmark outputs as real-world guarantees. Repeat experiments, record model/tool versions if you later add an LLM, and include limitations.

## Extending with an LLM

For a fair research experiment, keep the safety layer independent from the planner. You may later add a local Ollama model to suggest a plan, but:
1. Convert its proposed tool calls into a strict typed schema.
2. Reject tools not in the allowlist.
3. Never execute model-generated Python or shell commands.
4. Keep destructive actions disabled or simulated.
5. Treat LLM-based verification as advisory; deterministic policy checks remain authoritative.

## Tests

```powershell
pytest -q
```
