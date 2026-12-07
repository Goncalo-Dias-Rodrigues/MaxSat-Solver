import argparse
import re

import matplotlib.pyplot as plt
import pandas as pd

from src.benchmark_reporting import (
    DEFAULT_RESULTS,
    METRICS,
    MIN_RECOMMENDED_RUNS,
    PROJECT_ROOT,
    carregar_dados,
    instance_label,
    statistical_comparisons,
    summarize_runs,
)


OUTPUT_DIR = PROJECT_ROOT / "reports" / "tabelas"
TEMPLATE_ALGORITHMS = [
    ("NAHC", "Next Ascent Hill Climbing"),
    ("VNA", "Variable Neighbourhood Ascent"),
    ("MNAHC", "Multi-Start Next Ascent Hill Climbing"),
    ("MVNA", "Multi-Start Variable Neighbourhood Ascent"),
    ("SA", "Simulated Annealing"),
    ("GA", "Genetic Algorithm"),
]
TEMPLATE_FIRST_INSTANCES = [
    ("20-01", "uf20-01.cnf"),
    ("100-01", "uf100-01.cnf"),
    ("250-01", "uf250-01.cnf"),
]
TEMPLATE_COLUMNS = [
    "Instance",
    "Algorithm",
    "Mean clauses satisfied ± std",
    "Mean evaluations ± std",
]
TABLE_COLUMNS = [
    "Instância",
    "Métrica",
    "n",
    "Média",
    "Desvio padrão",
    "Mínimo",
    "Q1",
    "Mediana",
    "Q3",
    "Máximo",
]


def construir_tabela(resumo_algoritmo):
    """Converte as estatísticas por instância para uma tabela legível."""
    rows = []
    for _, summary in resumo_algoritmo.iterrows():
        for metric, label in METRICS.items():
            rows.append(
                {
                    "Instância": instance_label(summary["cnf_file"]),
                    "Métrica": label,
                    "n": int(summary["runs"]),
                    "Média": summary[f"{metric}_mean"],
                    "Desvio padrão": summary[f"{metric}_sd"],
                    "Mínimo": summary[f"{metric}_min"],
                    "Q1": summary[f"{metric}_q1"],
                    "Mediana": summary[f"{metric}_median"],
                    "Q3": summary[f"{metric}_q3"],
                    "Máximo": summary[f"{metric}_max"],
                }
            )
    return pd.DataFrame(rows, columns=TABLE_COLUMNS)


def formatar(tabela):
    """Format values for printing and table images; CSV exports stay numeric."""
    formatted = tabela.copy()
    precision = {
        "Solution quality (%)": 2,
        "Number of iterations": 1,
    }
    for column in TABLE_COLUMNS[3:]:
        formatted[column] = [
            "—" if pd.isna(value) else f"{value:.{precision[metric]}f}"
            for metric, value in zip(formatted["Métrica"], formatted[column])
        ]
    formatted["n"] = formatted["n"].astype(int).astype(str)
    return formatted


def guardar_imagem(tabela_formatada, titulo, caminho):
    line_count = len(tabela_formatada)
    fig, ax = plt.subplots(figsize=(16, max(2.5, 0.38 * (line_count + 2))))
    ax.axis("off")
    ax.set_title(titulo, fontsize=14, pad=14)
    table = ax.table(
        cellText=tabela_formatada.values,
        colLabels=tabela_formatada.columns,
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.auto_set_column_width(col=list(range(len(tabela_formatada.columns))))
    table.scale(1, 1.45)

    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor("#777777")
        cell.set_linewidth(0.6)
        if row == 0:
            cell.set_text_props(weight="bold")
            cell.set_facecolor("#d9eaf7")
        elif row % 2:
            cell.set_facecolor("#f4f6f8")

    fig.text(
        0.5,
        0.015,
        f"Desvio padrão amostral; recomenda-se pelo menos "
        f"{MIN_RECOMMENDED_RUNS} execuções por algoritmo e instância.",
        ha="center",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(caminho, dpi=180, bbox_inches="tight")
    plt.close(fig)


def nome_seguro(texto):
    return re.sub(r"[^\w\-]+", "_", str(texto))


def construir_tabela_template(dados, cnf_file):
    """Build the requested mean ± standard deviation table for one instance."""
    instance_runs = dados[dados["cnf_file"] == cnf_file]
    rows = []
    for abbreviation, algorithm in TEMPLATE_ALGORITHMS:
        runs = instance_runs[instance_runs["algorithm"] == algorithm]
        if runs.empty:
            clauses = evaluations = "—"
        else:
            clauses_mean = runs["best_result"].mean()
            clauses_sd = runs["best_result"].std(ddof=1)
            evaluations_mean = runs["number_evaluations"].mean()
            evaluations_sd = runs["number_evaluations"].std(ddof=1)
            clauses = (
                f"{clauses_mean:.2f} ± {clauses_sd:.2f}"
                if pd.notna(clauses_sd)
                else f"{clauses_mean:.2f} ± —"
            )
            evaluations = (
                f"{evaluations_mean:.2f} ± {evaluations_sd:.2f}"
                if pd.notna(evaluations_sd)
                else f"{evaluations_mean:.2f} ± —"
            )
        rows.append(
            {
                "Instance": instance_label(cnf_file),
                "Algorithm": abbreviation,
                "Mean clauses satisfied ± std": clauses,
                "Mean evaluations ± std": evaluations,
            }
        )
    return pd.DataFrame(rows, columns=TEMPLATE_COLUMNS)


def guardar_tabelas_template(dados, output_dir=OUTPUT_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    instance_files = {
        instance_label(cnf_file): cnf_file
        for cnf_file in dados["cnf_file"].drop_duplicates()
    }
    missing = [
        filename
        for _, filename in TEMPLATE_FIRST_INSTANCES
        if filename not in instance_files
    ]
    if missing:
        raise ValueError(f"Missing required template instances: {missing}")

    tabela = pd.concat(
        [
            construir_tabela_template(dados, instance_files[filename]).assign(
                Instance=label
            )
            for label, filename in TEMPLATE_FIRST_INSTANCES
        ],
        ignore_index=True,
    )
    titulo = "Mean ± standard deviation — first instances by size"
    print(f"\n=== {titulo} ===")
    print(tabela.to_string(index=False))
    tabela.to_csv(output_dir / "tabela_template_instancias_01.csv", index=False)
    guardar_imagem(
        tabela,
        titulo,
        output_dir / "tabela_template_instancias_01.png",
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate benchmark summary tables from a results CSV."
    )
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=DEFAULT_RESULTS,
        help="benchmark results CSV (default: reports/results.csv)",
    )
    parser.add_argument(
        "--template",
        action="store_true",
        help="generate one combined table for uf20-01, uf100-01, and uf250-01",
    )
    args = parser.parse_args(argv)

    dados = carregar_dados(args.csv_path)
    if args.template:
        guardar_tabelas_template(dados)
        print(f"\nCombined template saved to '{OUTPUT_DIR}'.")
        return

    resumo = summarize_runs(dados)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for algoritmo in resumo["algorithm"].drop_duplicates():
        tabela = construir_tabela(resumo[resumo["algorithm"] == algoritmo])
        tabela_formatada = formatar(tabela)
        base = nome_seguro(algoritmo)
        print(f"\n=== {algoritmo} ===")
        print(tabela_formatada.to_string(index=False))
        tabela.to_csv(OUTPUT_DIR / f"tabela_{base}.csv", index=False)
        guardar_imagem(
            tabela_formatada,
            f"{algoritmo} — estatísticas por instância",
            OUTPUT_DIR / f"tabela_{base}.png",
        )

    tests = statistical_comparisons(dados)
    if not tests.empty:
        tests["Instância"] = tests["cnf_file"].map(instance_label)
        tests.to_csv(OUTPUT_DIR / "testes_estatisticos.csv", index=False)
        print(
            f"\nTestes não paramétricos por instância guardados em "
            f"'{OUTPUT_DIR / 'testes_estatisticos.csv'}'."
        )

    insufficient = int((~resumo["minimum_runs_met"]).sum())
    print(
        f"\nAviso: {insufficient} de {len(resumo)} grupos algoritmo/instância "
        f"têm menos de {MIN_RECOMMENDED_RUNS} execuções independentes; "
        "interprete os resultados e testes com cautela."
    )
    print(f"Tabelas guardadas em '{OUTPUT_DIR}'.")


if __name__ == "__main__":
    main()
