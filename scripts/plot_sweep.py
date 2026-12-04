from pathlib import Path

from src.evaluation.plots import (
    build_metrics_heatmap,
    build_topology_facets,
    get_sample_sweep_df,
)


def main():
    df = get_sample_sweep_df()

    topology_fig = build_topology_facets(df)
    heatmap_fig = build_metrics_heatmap(df)

    # Save interactive HTML files under outputs/
    out_dir = Path("outputs")
    out_dir.mkdir(exist_ok=True)
    topology_fig.write_html(out_dir / "topology_facets.html")
    heatmap_fig.write_html(out_dir / "metrics_heatmap.html")

    # Open both plots in your browser
    topology_fig.show()
    heatmap_fig.show()


if __name__ == "__main__":
    main()
