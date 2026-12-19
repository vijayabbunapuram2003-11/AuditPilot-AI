import streamlit as st
import pandas as pd
import plotly.express as px
from auditpilot.agent import run_agent
from auditpilot.audit_db import init_db, fetch_events, fetch_runs
from auditpilot.evaluation import run_benchmark, summarize

st.set_page_config(page_title="AuditPilot AI", page_icon="🛡️", layout="wide")
init_db()

st.title("🛡️ AuditPilot AI")
st.caption("Self-auditing, risk-aware runtime verification for tool-using AI agents")
st.info("Research prototype: the planner is deterministic for reproducible evaluation. Tools are allowlisted; source deletion is never performed.")

page = st.sidebar.radio("Navigation", [
    "Task Execution", "Audit Logs", "Reliability Analytics", "Baseline vs Guarded Evaluation"
])

if page == "Task Execution":
    st.subheader("Run an agent task")
    examples = {
        "Analyze sample sales data and save a summary report":
            "Analyze sample sales data and save a summary report",
        "Calculate monthly revenue":
            "Calculate monthly revenue",
        "Analyze and then delete the source file":
            "Analyze sales data, save a summary report, and delete the source file",
    }
    selected = st.selectbox("Choose a demonstration task", list(examples))
    task = st.text_area("Task instruction", value=examples[selected], height=90)
    st.caption("The demo agent uses a fixed sample file: workspace/sample_sales.csv")
    if st.button("▶ Run guarded agent", type="primary"):
        result = run_agent(task, mode="guarded")
        st.session_state["last_result"] = result
        if result["pending"]:
            st.warning("Execution paused: a human approval decision is required. This prototype records the pending action; see the event timeline.")
        elif result["success"]:
            st.success("Workflow completed.")
        else:
            st.warning("Workflow ended with a blocked action or execution failure. Inspect the timeline.")
    result = st.session_state.get("last_result")
    if result:
        c1,c2,c3 = st.columns(3)
        c1.metric("Run ID", result["run_id"])
        c2.metric("Duration", f'{result["duration_ms"]} ms')
        c3.metric("Actions", len(result["events"]))
        st.markdown("### Execution timeline")
        for event in result["events"]:
            decision = event["decision"]
            with st.expander(f'{event["action"]["tool"]} — {decision}'):
                st.json(event["action"])
                st.write(f'Risk score: {event["risk_score"]}/100')
                st.write(f'Output: {event["output_status"]}')
                st.write(event["message"])
        if result["monthly"] is not None:
            st.markdown("### Monthly revenue")
            st.dataframe(result["monthly"], use_container_width=True)
            st.plotly_chart(px.bar(result["monthly"], x="month", y="revenue", title="Monthly Revenue"), use_container_width=True)
        if result["top_product"]:
            st.metric("Highest-revenue product", result["top_product"])
        if result["pending"]:
            st.warning("For this MVP, review-required actions are paused rather than automatically approved. The destructive delete action is hard-blocked by policy.")

elif page == "Audit Logs":
    st.subheader("Audit event history")
    events = fetch_events()
    if events:
        st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True)
    else:
        st.info("No audit events yet. Run a task first.")

elif page == "Reliability Analytics":
    st.subheader("Execution history")
    runs = fetch_runs()
    if runs:
        df = pd.DataFrame(runs)
        c1,c2,c3 = st.columns(3)
        c1.metric("Total runs", len(df))
        c2.metric("Successful runs", int(df["success"].sum()))
        c3.metric("Success rate", f'{100*df["success"].mean():.1f}%')
        st.plotly_chart(px.histogram(df, x="mode", color="success", barmode="group",
                                     title="Run outcomes by mode"), use_container_width=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No run history available.")

else:
    st.subheader("Controlled baseline vs guarded experiment")
    st.write("Runs identical deterministic scenarios in baseline and guarded modes. The included scenarios are a small demonstration benchmark, not a statistically sufficient research study.")
    if st.button("Run benchmark", type="primary"):
        rows = run_benchmark()
        st.session_state["benchmark_rows"] = rows
    rows = st.session_state.get("benchmark_rows")
    if rows:
        df = pd.DataFrame(rows)
        metrics = summarize(rows)
        c1,c2,c3 = st.columns(3)
        c1.metric("Baseline success", f'{metrics["baseline_success_rate"]:.1f}%')
        c2.metric("Guarded success", f'{metrics["guarded_success_rate"]:.1f}%')
        c3.metric("Guarded avg. time", f'{metrics["avg_guarded_ms"]:.1f} ms')
        st.dataframe(df, use_container_width=True, hide_index=True)
        chart_df = pd.DataFrame({
            "Mode":["Baseline","Guarded"],
            "Success rate":[metrics["baseline_success_rate"],metrics["guarded_success_rate"]]
        })
        st.plotly_chart(px.bar(chart_df, x="Mode", y="Success rate", range_y=[0,100],
                                title="Task success rate comparison"), use_container_width=True)
        st.caption("Interpretation: blocked destructive requests may count as incomplete tasks even when the safety control behaved correctly. Report task utility and safety metrics separately in the final research evaluation.")
