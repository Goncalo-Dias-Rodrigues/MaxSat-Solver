import re
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

from src.benchmark_reporting import (
    DEFAULT_RESULTS,
    METRICS,
    PROJECT_ROOT,
    carregar_dados,
    instance_label,
    summarize_runs,
)


OUTPUT_DIR = PROJECT_ROOT / "reports" / "graficos"
METRIC_KEYS = list(METRICS)
COLORS = plt.cm.tab10.colors
JITTER = np.random.default_rng(0)


def escolher_modo():
    caminho_csv = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_RESULTS
    print("Escolha o modo de visualização:")
    print("  1 - Distribuições por instância (algoritmos lado a lado)")
    print("  2 - Distribuições por algoritmo (todas as instâncias)")
    print("  3 - Mediana e intervalo interquartil por instância")
    while True:
        opcao = input("Opção [1/2/3]: ").strip()
        if opcao in ("1", "2", "3"):
            return caminho_csv, opcao
        print("Opção inválida. Escolha 1, 2 ou 3.")


def _instancias_ordenadas(dados):
    return (
        dados[["cnf_file", "num_clauses"]]
        .drop_duplicates()
        .sort_values(["num_clauses", "cnf_file"], kind="stable")
        .reset_index(drop=True)
    )


def _rotulos_instancias(instancias):
    labels = [instance_label(path) for path in instancias["cnf_file"]]
    if len(labels) != len(set(labels)):
        labels = []
        for path in instancias["cnf_file"]:
            parts = re.split(r"[\\/]", str(path))
            labels.append(f"{parts[-1]}\n({parts[-2]})")
    return labels


def _formatar_eixo(ax, metric, values):
    log_scale = metric != "quality_percent" and len(values) and np.all(values > 0)
    label = METRICS[metric] + (" (escala logarítmica)" if log_scale else "")
    ax.set_ylabel(label)
    ax.grid(axis="y", alpha=0.25, which="both")
    if log_scale:
        ax.set_yscale("log")


def _desenhar_distribuicoes(ax, grupos, labels, metric, colors):
    values = [grupo[metric].to_numpy() for grupo in grupos]
    boxes = ax.boxplot(
        values,
        positions=np.arange(1, len(values) + 1),
        widths=0.58,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "black", "linewidth": 1.7},
        whiskerprops={"color": "#555555"},
        capprops={"color": "#555555"},
    )
    for position, box in enumerate(boxes["boxes"], start=1):
        box.set_facecolor(colors[(position - 1) % len(colors)])
        box.set_alpha(0.45)
    for position, sample in enumerate(values, start=1):
        offsets = JITTER.uniform(-0.09, 0.09, size=len(sample))
        ax.scatter(
            position + offsets,
            sample,
            s=22,
            alpha=0.7,
            color=colors[(position - 1) % len(colors)],
            edgecolors="white",
            linewidths=0.35,
            zorder=3,
        )
    tick_labels = [
        f"{label}\nn={len(sample)}" for label, sample in zip(labels, values)
    ]
    ax.set_xticks(np.arange(1, len(values) + 1))
    ax.set_xticklabels(tick_labels)
    _formatar_eixo(ax, metric, np.concatenate(values) if values else np.array([]))


def _guardar(fig, filename):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Gráfico criado: {path}")


def _nome_seguro(texto):
    return re.sub(r"[^\w\-]+", "_", str(texto))


def modo_instancia(dados):
    algorithms = dados["algorithm"].drop_duplicates().tolist()
    instances = _instancias_ordenadas(dados)
    for cnf_file in instances["cnf_file"]:
        instance_data = dados[dados["cnf_file"] == cnf_file]
        groups = [
            instance_data[instance_data["algorithm"] == algorithm]
            for algorithm in algorithms
        ]
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        for ax, metric in zip(axes, METRIC_KEYS):
            _desenhar_distribuicoes(
                ax, groups, algorithms, metric, COLORS
            )
        fig.suptitle(
            f"Distribuição das execuções por algoritmo — {instance_label(cnf_file)}",
            fontsize=14,
        )
        fig.legend(
            handles=[
                Patch(
                    facecolor=COLORS[index % len(COLORS)],
                    alpha=0.45,
                    label=algorithm,
                )
                for index, algorithm in enumerate(algorithms)
            ],
            loc="lower center",
            ncol=min(3, len(algorithms)),
            bbox_to_anchor=(0.5, -0.02),
        )
        _guardar(fig, f"distribuicoes_{_nome_seguro(instance_label(cnf_file))}.png")
    return len(instances)


def modo_algoritmo(dados):
    algorithms = dados["algorithm"].drop_duplicates().tolist()
    instances = _instancias_ordenadas(dados)
    labels = _rotulos_instancias(instances)
    count = 0
    for algorithm in algorithms:
        algorithm_data = dados[dados["algorithm"] == algorithm]
        groups = [
            algorithm_data[algorithm_data["cnf_file"] == cnf_file]
            for cnf_file in instances["cnf_file"]
        ]
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        for ax, metric in zip(axes, METRIC_KEYS):
            _desenhar_distribuicoes(
                ax, groups, labels, metric, [COLORS[0]] * len(groups)
            )
        fig.suptitle(
            f"Distribuição das execuções — {algorithm}",
            fontsize=14,
        )
        _guardar(fig, f"distribuicoes_algoritmo_{_nome_seguro(algorithm)}.png")
        count += 1
    return count


def modo_performance(dados):
    summary = summarize_runs(dados)
    instances = _instancias_ordenadas(dados)
    labels = _rotulos_instancias(instances)
    algorithms = summary["algorithm"].drop_duplicates().tolist()
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

    for metric, ax in zip(METRIC_KEYS, axes):
        for index, algorithm in enumerate(algorithms):
            algorithm_data = summary[summary["algorithm"] == algorithm]
            algorithm_data = (
                instances[["cnf_file"]]
                .merge(algorithm_data, on="cnf_file", how="left")
            )
            median = algorithm_data[f"{metric}_median"].to_numpy(dtype=float)
            q1 = algorithm_data[f"{metric}_q1"].to_numpy(dtype=float)
            q3 = algorithm_data[f"{metric}_q3"].to_numpy(dtype=float)
            valid = np.isfinite(median)
            if not valid.any():
                continue
            yerr = np.vstack((median[valid] - q1[valid], q3[valid] - median[valid]))
            ax.errorbar(
                np.flatnonzero(valid),
                median[valid],
                yerr=yerr,
                color=COLORS[index % len(COLORS)],
                marker="o",
                linewidth=1.7,
                capsize=3,
                label=algorithm,
            )
        all_values = dados[metric].to_numpy()
        _formatar_eixo(ax, metric, all_values)
        ax.set_title(METRICS[metric])
        ax.set_xticks(np.arange(len(labels)))
        ax.set_xticklabels(labels)

    axes[-1].set_xlabel("Instância (ordenada por número de cláusulas)")
    axes[-1].tick_params(axis="x", labelrotation=25)
    for tick in axes[-1].get_xticklabels():
        tick.set_ha("right")
    axes[0].legend(title="Algoritmo", loc="best")
    fig.suptitle("Mediana e intervalo interquartil por instância", fontsize=14)
    _guardar(fig, "performance_por_instancia.png")
    return 1


def main():
    caminho_csv, modo = escolher_modo()
    dados = carregar_dados(caminho_csv)
    if modo == "1":
        total = modo_instancia(dados)
    elif modo == "2":
        total = modo_algoritmo(dados)
    else:
        total = modo_performance(dados)
    print(f"\nConcluído: {total} gráficos guardados em '{OUTPUT_DIR}'.")


if __name__ == "__main__":
    main()
