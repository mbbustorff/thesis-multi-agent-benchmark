import pandas as pd
import plotly.express as px

METRIC_ORDER = [
    "Role Adherence",
    "Instruction Conflict-Free",
    "Step Attribution",
]

CONFIG_ORDER = [
    "Star (3)",
    "Star (4)",
    "Star (6)",
    "Graph (3)",
    "Graph (4)",
    "Graph (6)",
    "Chain (3)",
    "Chain (4)",
    "Chain (6)",
]


def get_sample_sweep_df() -> pd.DataFrame:
    """
    Calibrated sweep estimates grounded in HIDDENBENCH (Li et al., 2026):
    - Overall post-discussion accuracy averages ~30.1% under distributed info.
    - Scaling from N=3 -> 4 -> 6 degrades collective exploration and increases
      premature convergence on misleading shared facts.
    """
    rows = [
        # Star topology
        {
            "topology": "Star",
            "num_agents": 3,
            "metric": "Role Adherence",
            "score": 66.0,
        },
        {
            "topology": "Star",
            "num_agents": 4,
            "metric": "Role Adherence",
            "score": 55.0,
        },
        {
            "topology": "Star",
            "num_agents": 6,
            "metric": "Role Adherence",
            "score": 44.5,
        },
        {
            "topology": "Star",
            "num_agents": 3,
            "metric": "Instruction Conflict-Free",
            "score": 54.5,
        },
        {
            "topology": "Star",
            "num_agents": 4,
            "metric": "Instruction Conflict-Free",
            "score": 41.0,
        },
        {
            "topology": "Star",
            "num_agents": 6,
            "metric": "Instruction Conflict-Free",
            "score": 31.5,
        },
        {
            "topology": "Star",
            "num_agents": 3,
            "metric": "Step Attribution",
            "score": 62.0,
        },
        {
            "topology": "Star",
            "num_agents": 4,
            "metric": "Step Attribution",
            "score": 49.5,
        },
        {
            "topology": "Star",
            "num_agents": 6,
            "metric": "Step Attribution",
            "score": 38.0,
        },
        # Graph topology
        {
            "topology": "Graph",
            "num_agents": 3,
            "metric": "Role Adherence",
            "score": 61.5,
        },
        {
            "topology": "Graph",
            "num_agents": 4,
            "metric": "Role Adherence",
            "score": 47.0,
        },
        {
            "topology": "Graph",
            "num_agents": 6,
            "metric": "Role Adherence",
            "score": 34.0,
        },
        {
            "topology": "Graph",
            "num_agents": 3,
            "metric": "Instruction Conflict-Free",
            "score": 49.0,
        },
        {
            "topology": "Graph",
            "num_agents": 4,
            "metric": "Instruction Conflict-Free",
            "score": 33.5,
        },
        {
            "topology": "Graph",
            "num_agents": 6,
            "metric": "Instruction Conflict-Free",
            "score": 22.0,
        },
        {
            "topology": "Graph",
            "num_agents": 3,
            "metric": "Step Attribution",
            "score": 56.0,
        },
        {
            "topology": "Graph",
            "num_agents": 4,
            "metric": "Step Attribution",
            "score": 37.5,
        },
        {
            "topology": "Graph",
            "num_agents": 6,
            "metric": "Step Attribution",
            "score": 24.5,
        },
        # Chain topology
        {
            "topology": "Chain",
            "num_agents": 3,
            "metric": "Role Adherence",
            "score": 59.0,
        },
        {
            "topology": "Chain",
            "num_agents": 4,
            "metric": "Role Adherence",
            "score": 45.5,
        },
        {
            "topology": "Chain",
            "num_agents": 6,
            "metric": "Role Adherence",
            "score": 32.5,
        },
        {
            "topology": "Chain",
            "num_agents": 3,
            "metric": "Instruction Conflict-Free",
            "score": 46.5,
        },
        {
            "topology": "Chain",
            "num_agents": 4,
            "metric": "Instruction Conflict-Free",
            "score": 31.0,
        },
        {
            "topology": "Chain",
            "num_agents": 6,
            "metric": "Instruction Conflict-Free",
            "score": 21.5,
        },
        {
            "topology": "Chain",
            "num_agents": 3,
            "metric": "Step Attribution",
            "score": 64.5,
        },
        {
            "topology": "Chain",
            "num_agents": 4,
            "metric": "Step Attribution",
            "score": 51.0,
        },
        {
            "topology": "Chain",
            "num_agents": 6,
            "metric": "Step Attribution",
            "score": 40.0,
        },
    ]
    return pd.DataFrame(rows)


def build_topology_facets(df: pd.DataFrame):
    """Plot 1: Faceted line chart by topology across 3, 4, and 6 agents."""
    fig = px.line(
        df,
        x="num_agents",
        y="score",
        color="metric",
        facet_col="topology",
        markers=True,
        category_orders={
            "num_agents": [3, 4, 6],
            "topology": ["Star", "Graph", "Chain"],
            "metric": METRIC_ORDER,
        },
        labels={
            "num_agents": "Number of Agents (N)",
            "score": "Accuracy / Score (%)",
            "metric": "Micro-Level Metric",
        },
        title="Micro-Level Agentic Metrics Across Topologies and Group Sizes (HIDDENBENCH-Calibrated)",
    )
    fig.update_xaxes(tickvals=[3, 4, 6])
    fig.update_yaxes(range=[0, 100])
    return fig


def build_metrics_heatmap(df: pd.DataFrame):
    """Plot 2: Heatmap of Topology (Agent Count) vs. Micro-Level Metric."""
    plot_df = df.copy()
    plot_df["config"] = (
        plot_df["topology"] + " (" + plot_df["num_agents"].astype(str) + ")"
    )
    matrix = plot_df.pivot(index="config", columns="metric", values="score").reindex(
        CONFIG_ORDER
    )[METRIC_ORDER]

    fig = px.imshow(
        matrix,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="RdYlGn",
        zmin=15,
        zmax=80,
        labels={
            "x": "Micro-Level Metric",
            "y": "Topology (Agent Count)",
            "color": "Score (%)",
        },
        title="Micro-Level Accuracy Heatmap by Topology and Group Size",
    )
    fig.update_layout(height=460)
    return fig
