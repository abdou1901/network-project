import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "reports" / "plots"
OUT.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid")


def heatmap_whitebox():
    df = pd.read_csv(ROOT / "experiment_results" / "whitebox_results.csv")
    df = df[df["epsilon"].isin([0.25, 0.5])]
    for attack in df["attack_name"].unique():
        subset = df[(df["attack_name"] == attack) & (df["epsilon"] == 0.5)]
        if subset.empty:
            continue
        pivot = subset.pivot_table(
            index="source_model",
            columns="evaluation_target",
            values="attack_success_rate",
            aggfunc="mean",
        )
        fig, ax = plt.subplots(figsize=(9, 5))
        sns.heatmap(pivot, annot=True, fmt=".3f", cmap="Reds", vmin=0, vmax=1, ax=ax)
        ax.set_title(f"{attack.upper()} transfer ASR at epsilon 0.5")
        ax.set_xlabel("Evaluation target")
        ax.set_ylabel("Source model")
        fig.tight_layout()
        fig.savefig(OUT / f"{attack}_transfer_heatmap.png", dpi=180)
        plt.close(fig)


def strength_plot():
    df = pd.read_csv(ROOT / "experiment_results" / "whitebox_results.csv")
    fgsm = df[df["attack_name"] == "fgsm"]
    pivot = fgsm.groupby(["source_model", "epsilon"])["attack_success_rate"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.lineplot(data=pivot, x="epsilon", y="attack_success_rate", hue="source_model", marker="o", ax=ax)
    ax.set_ylim(0, 1)
    ax.set_title("FGSM mean transfer ASR vs perturbation strength")
    ax.set_xlabel("Standardized epsilon")
    ax.set_ylabel("Mean transfer ASR")
    fig.tight_layout()
    fig.savefig(OUT / "fgsm_strength_vs_asr.png", dpi=180)
    plt.close(fig)


def corruption_plot():
    df = pd.read_csv(ROOT / "experiment_results" / "feature_corruption_results.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.lineplot(data=df, x="intensity", y="macro_f1", hue="model", marker="o", ax=ax)
    ax.set_ylim(0, 1)
    ax.set_title("Feature-corruption robustness on TEST A")
    ax.set_xlabel("Gaussian noise intensity")
    ax.set_ylabel("Macro-F1")
    fig.tight_layout()
    fig.savefig(OUT / "feature_corruption_curves.png", dpi=180)
    plt.close(fig)


def surrogate_plot():
    df = pd.read_csv(ROOT / "experiment_results" / "surrogate_transfer_results.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=df, x="target_model", y="transfer_success_rate", hue="experiment", ax=ax)
    ax.set_ylim(0, 1)
    ax.set_title("Gray-box vs B2 zero-query transfer ASR")
    ax.set_xlabel("Target model")
    ax.set_ylabel("Transfer ASR")
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    fig.savefig(OUT / "graybox_vs_b2.png", dpi=180)
    plt.close(fig)


def b1_plot():
    hard = pd.read_csv(ROOT / "experiment_results" / "b1_hard_results.csv")
    score = pd.read_csv(ROOT / "experiment_results" / "b1_score_results.csv")
    hard["oracle"] = "Hard-label"
    score["oracle"] = "Score"
    df = pd.concat([hard, score], ignore_index=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.lineplot(data=df, x="query_budget", y="surrogate_agreement", hue="oracle", marker="o", ax=axes[0])
    axes[0].set_ylim(0, 1)
    axes[0].set_title("Surrogate agreement")
    sns.lineplot(data=df, x="query_budget", y="transfer_success_rate", hue="oracle", marker="o", ax=axes[1])
    axes[1].set_ylim(0, 1)
    axes[1].set_title("Transfer ASR")
    fig.tight_layout()
    fig.savefig(OUT / "b1_hard_vs_score.png", dpi=180)
    plt.close(fig)


def main():
    heatmap_whitebox()
    strength_plot()
    corruption_plot()
    surrogate_plot()
    b1_plot()


if __name__ == "__main__":
    main()
