import csv
import re
import sys
from pathlib import Path

import pandas as pd
from scipy import stats

from src.result_manager import DEFAULT_RESULTS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MIN_RECOMMENDED_RUNS = 30

REQUIRED_COLUMNS = [
    "cnf_file",
    "algorithm",
    "execution",
    "num_variables",
    "num_clauses",
    "number_evaluations",
    "execution_time_seconds",
    "best_result",
]
METRICS = {
    "quality_percent": "Solution quality (%)",
    "number_iterations": "Number of iterations",
}


def carregar_dados(caminho_csv=DEFAULT_RESULTS):
    original_field_limit = csv.field_size_limit()
    try:
        try:
            csv.field_size_limit(sys.maxsize)
        except OverflowError:
            csv.field_size_limit(2**31 - 1)
        df = pd.read_csv(caminho_csv, sep=None, engine="python", dtype=str)
    finally:
        csv.field_size_limit(original_field_limit)
    df.columns = [column.strip() for column in df.columns]

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required benchmark columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()
    df["algorithm"] = df["algorithm"].fillna("").str.strip()
    df["cnf_file"] = df["cnf_file"].fillna("").str.strip()
    numeric_columns = [
        "execution",
        "num_variables",
        "num_clauses",
        "number_evaluations",
        "execution_time_seconds",
        "best_result",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column].str.strip().str.replace(",", ".", regex=False),
            errors="coerce",
        )

    valid = (
        df["algorithm"].ne("")
        & df["cnf_file"].ne("")
        & df[numeric_columns].notna().all(axis=1)
        & df["execution"].gt(0)
        & df["num_variables"].ge(0)
        & df["num_clauses"].gt(0)
        & df["number_evaluations"].ge(0)
        & df["execution_time_seconds"].ge(0)
        & df["best_result"].between(0, df["num_clauses"])
    )
    discarded = int((~valid).sum())
    if discarded:
        print(f"Warning: discarded {discarded} invalid benchmark rows.")
    df = df.loc[valid].copy()
    if df.empty:
        raise ValueError("No valid benchmark runs were found.")

    run_ids = ["algorithm", "cnf_file", "execution"]
    duplicates = df.duplicated(run_ids, keep=False)
    if duplicates.any():
        examples = df.loc[duplicates, run_ids].head().to_dict("records")
        raise ValueError(
            "Duplicate algorithm/instance/execution identifiers prevent "
            f"counting independent runs reliably: {examples}"
        )

    df["num_variables"] = df["num_variables"].astype(int)
    df["num_clauses"] = df["num_clauses"].astype(int)
    df["execution"] = df["execution"].astype(int)
    df["quality_percent"] = 100 * df["best_result"] / df["num_clauses"]
    df["number_iterations"] = df["number_evaluations"]
    return df


def instance_label(cnf_file):
    return re.split(r"[\\/]", str(cnf_file))[-1]


def summarize_runs(df):
    grouping = ["algorithm", "cnf_file", "num_variables", "num_clauses"]
    rows = []
    for keys, runs in df.groupby(grouping, sort=False):
        row = dict(zip(grouping, keys))
        row["runs"] = len(runs)
        row["minimum_runs_met"] = len(runs) >= MIN_RECOMMENDED_RUNS
        for metric in ("best_result", *METRICS):
            values = runs[metric]
            row[f"{metric}_mean"] = values.mean()
            row[f"{metric}_sd"] = values.std(ddof=1)
            row[f"{metric}_min"] = values.min()
            row[f"{metric}_q1"] = values.quantile(0.25)
            row[f"{metric}_median"] = values.median()
            row[f"{metric}_q3"] = values.quantile(0.75)
            row[f"{metric}_max"] = values.max()
        rows.append(row)
    return pd.DataFrame(rows)


def _holm_adjust(p_values):
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted = [1.0] * len(p_values)
    running_max = 0.0
    count = len(p_values)
    for rank, index in enumerate(order):
        corrected = min(1.0, (count - rank) * p_values[index])
        running_max = max(running_max, corrected)
        adjusted[index] = running_max
    return adjusted


def statistical_comparisons(df):
    """Run two-sided Mann–Whitney or Kruskal–Wallis tests per instance."""
    rows = []
    for metric in METRICS:
        for cnf_file, instance_runs in df.groupby("cnf_file", sort=False):
            groups = [
                (algorithm, values[metric].to_numpy())
                for algorithm, values in instance_runs.groupby(
                    "algorithm", sort=False
                )
            ]
            groups = [(algorithm, sample) for algorithm, sample in groups if len(sample) >= 2]
            if len(groups) < 2:
                continue
            algorithms, samples = zip(*groups)
            if all((sample == samples[0][0]).all() for sample in samples):
                p_value = 1.0
            elif len(samples) == 2:
                p_value = stats.mannwhitneyu(
                    samples[0], samples[1], alternative="two-sided"
                ).pvalue
            else:
                p_value = stats.kruskal(*samples).pvalue
            rows.append(
                {
                    "cnf_file": cnf_file,
                    "metric": metric,
                    "test": "Mann–Whitney U" if len(samples) == 2 else "Kruskal–Wallis",
                    "algorithms_compared": len(samples),
                    "algorithms": "; ".join(algorithms),
                    "sample_sizes": ", ".join(str(len(sample)) for sample in samples),
                    "minimum_runs_met": all(
                        len(sample) >= MIN_RECOMMENDED_RUNS for sample in samples
                    ),
                    "p_value": p_value,
                }
            )

    results = pd.DataFrame(rows)
    if results.empty:
        return results
    results["p_value_holm"] = 1.0
    for _, indices in results.groupby("metric").groups.items():
        results.loc[indices, "p_value_holm"] = _holm_adjust(
            results.loc[indices, "p_value"].tolist()
        )
    results["significant_at_0_05"] = results["p_value_holm"] < 0.05
    return results
