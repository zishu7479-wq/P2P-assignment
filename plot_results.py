import json
import matplotlib.pyplot as plt

with open("results.json", "r") as f:
    results = json.load(f)

WORKLOAD_SIZES = [10, 20, 40]

def values_for(mode, key):
    rows = [r for r in results if r["mode"] == mode]
    rows.sort(key=lambda r: r["num_queries"])
    return [r[key] for r in rows]


# Latency is stored in seconds, multiply by 1000 to show milliseconds
flood_latency = [v * 1000 for v in values_for("flood", "avg_latency")]
walk_latency = [v * 1000 for v in values_for("walk", "avg_latency")]

flood_throughput = values_for("flood", "throughput")
walk_throughput = values_for("walk", "throughput")

# Success rate is a fraction (0-1); multiply by 100 to show a percentage
flood_success = [v * 100 for v in values_for("flood", "success_rate")]
walk_success = [v * 100 for v in values_for("walk", "success_rate")]


# Positions for the side-by-side bars
x = range(len(WORKLOAD_SIZES))
bar_width = 0.35
x_flood = [i - bar_width / 2 for i in x]
x_walk = [i + bar_width / 2 for i in x]


def label_bars(ax, bars, fmt="{:.1f}"):
    for bar in bars:
        height = bar.get_height()
        ax.annotate(fmt.format(height),
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=8)


def make_chart(filename, title, ylabel, flood_vals, walk_vals,
               value_format="{:.1f}", log_scale=False, y_top=None):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    flood_bars = ax.bar(x_flood, flood_vals, bar_width,
                        label="Flooding", color="#377ADD")
    walk_bars = ax.bar(x_walk, walk_vals, bar_width,
                       label="Random walk", color="#E09F27")
    label_bars(ax, flood_bars, value_format)
    label_bars(ax, walk_bars, value_format)

    if log_scale:
        ax.set_yscale("log")
    if y_top is not None:
        ax.set_ylim(0, y_top)

    ax.set_xlabel("Number of queries in the workload")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_xticks(list(x))
    ax.set_xticklabels(WORKLOAD_SIZES)
    ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=True)
    fig.tight_layout()
    fig.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close(fig)


# Chart 1: latency
make_chart("chart_latency.png",
           "Search latency: flooding vs random walk",
           "Average latency (ms)",
           flood_latency, walk_latency,
           value_format="{:.2f}")

# Chart 2: throughput
make_chart("chart_throughput.png",
           "Throughput: flooding vs random walk",
           "Throughput (queries/sec, log scale)",
           flood_throughput, walk_throughput,
           value_format="{:.1f}", log_scale=True)

# Chart 3: success rate
make_chart("chart_success.png",
           "Search success rate: flooding vs random walk",
           "Success rate (%)",
           flood_success, walk_success,
           value_format="{:.0f}%", y_top=115)

print("Saved chart_latency.png, chart_throughput.png, chart_success.png")