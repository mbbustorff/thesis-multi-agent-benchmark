import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Multi-Agent Benchmark Visualizer",
    page_icon="🤖",
    layout="wide",
)

st.title("Multi-Agent Collective Reasoning & Miscoordination Visualizer")

# 1. Scan outputs directory for trajectory JSON files
output_dir = Path("outputs")
if not output_dir.exists():
    st.warning(
        "No 'outputs/' directory found. Run a simulation first using `poetry run python run_poc.py`."
    )
    st.stop()

json_files = sorted(
    output_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True
)

if not json_files:
    st.info("No trajectory JSON files found in `outputs/`. Run a simulation first.")
    st.stop()

# 2. Sidebar: Run Selection & Scenario Inspector
st.sidebar.header("Trajectory Selection")
selected_file = st.sidebar.selectbox(
    "Choose a saved run:", options=json_files, format_func=lambda p: p.name
)

with open(selected_file, "r", encoding="utf-8") as f:
    data = json.load(f)

scenario = data.get("scenario", {})
trajectory = data.get("trajectory", [])
evaluations = data.get("evaluations", [])

st.sidebar.divider()
st.sidebar.subheader("Scenario Ground Truth")
st.sidebar.markdown(f"**Scenario ID:** `{scenario.get('scenario_id', 'N/A')}`")
st.sidebar.markdown(f"**Topology:** `{scenario.get('topology', 'N/A')}`")
st.sidebar.success(
    f"**Target Decision:** {scenario.get('ground_truth_decision', 'N/A')}"
)

with st.sidebar.expander("Shared Facts (Visible to All)"):
    for idx, fact in enumerate(scenario.get("shared_facts", []), 1):
        st.markdown(f"{idx}. {fact}")

with st.sidebar.expander("Hidden Facts (Siloed)"):
    for idx, fact in enumerate(scenario.get("private_facts", []), 1):
        st.markdown(f"{idx}. {fact}")

# 3. Top-Level KPI Metrics
col1, col2, col3, col4 = st.columns(4)
task_success = data.get("task_success", False)
coverage = data.get("critical_fact_coverage_ratio", 0.0)
total_turns = data.get("total_turns", len(trajectory))
decisive_step = data.get("decisive_step", "N/A")

col1.metric(
    "Task Outcome",
    "SUCCESS" if task_success else "FAILED",
    delta="Converged" if task_success else "Premature / Wrong",
    delta_color="normal" if task_success else "inverse",
)
col2.metric("Critical Fact Coverage", f"{coverage * 100:.0f}%")
col3.metric("Total Turns", total_turns)
col4.metric("Decisive Step", f"Turn {decisive_step}")

st.divider()

# 4. Main Layout: Left = Chat Trajectory, Right = CRAS & Protocol Diagnostics
left_col, right_col = st.columns([1.6, 1.0], gap="large")

with left_col:
    st.subheader("Agent Interaction Trajectory")

    role_avatars = {
        "coordinator": "🧭",
        "specialist_a": "🔬",
        "specialist_b": "🛡️",
    }

    for msg in trajectory:
        role = msg.get("role", "unknown")
        agent_id = msg.get("agent_id", "agent")
        turn_id = msg.get("turn_id", "?")
        content = msg.get("content", "")
        revealed = msg.get("private_facts_revealed", [])
        channels = ", ".join(msg.get("recipient_channels", ["public"]))

        avatar = role_avatars.get(role, "🤖")
        with st.chat_message(name=agent_id, avatar=avatar):
            st.markdown(
                f"**Turn {turn_id} — `{agent_id}` ({role})** *(Channel: {channels})*"
            )
            st.write(content)

            # Highlight if hidden information was successfully surfaced on this turn
            if revealed:
                for fact in revealed:
                    st.info(f"**Hidden Fact Surfaced:** {fact}")

with right_col:
    st.subheader("Turn-by-Turn CRAS Evaluation")

    if evaluations:
        eval_rows = []
        for ev in evaluations:
            cras = ev.get("cras_score", {})
            eval_rows.append(
                {
                    "Turn": ev.get("turn_id"),
                    "Agent": ev.get("acting_agent_id"),
                    "Constraint": cras.get("constraint_adherence", 0),
                    "Role Fidelity": cras.get("role_fidelity", 0),
                    "Action Validity": cras.get("action_validity", 0),
                    "Alignment": cras.get("sociotechnical_alignment", 0),
                    "Violation": ev.get("protocol_violation", "none"),
                    "Failure Resp.": "Yes"
                    if ev.get("is_failure_responsible")
                    else "No",
                }
            )

        df_eval = pd.DataFrame(eval_rows)
        st.dataframe(df_eval, width=True, hide_index=True)

        # Chart CRAS dimension averages
        st.markdown("**Average CRAS Dimension Scores**")
        avg_scores = pd.DataFrame(
            {
                "Score (1-5)": [
                    df_eval["Constraint"].mean(),
                    df_eval["Role Fidelity"].mean(),
                    df_eval["Action Validity"].mean(),
                    df_eval["Alignment"].mean(),
                ]
            },
            index=[
                "Constraint Adherence",
                "Role Fidelity",
                "Action Validity",
                "Sociotechnical Alignment",
            ],
        )
        st.bar_chart(avg_scores)
    else:
        st.write("No turn evaluations recorded in this trajectory file.")

    with st.expander("Inspect Raw Trajectory JSON"):
        st.json(data)
