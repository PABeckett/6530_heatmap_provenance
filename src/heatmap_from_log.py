import json
from pathlib import Path
from collections import defaultdict
import argparse

import numpy as np
import matplotlib.pyplot as plt

from .queries import QUERIES


def load_events(log_path: Path):
    events = []
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            events.append(json.loads(line))
    return events


def load_base_tables(cfg_path: Path) -> set[str]:
    with cfg_path.open("r", encoding="utf-8") as f:
        cfg = json.load(f)
    base_tables = cfg.get("base_tables")

    return set(base_tables)


def build_matrix(events, base_tables: set[str]):

    sql_to_qid = {sql.strip(): qid for qid, times, sql in QUERIES}

    table_set = set()
    qid_set = set()
    counts = defaultdict(int)
    times = defaultdict(float)

    for ev in events:
        sql = ev.get("sql", "").strip()
        qid = sql_to_qid.get(sql, "UNKNOWN")
        qid_set.add(qid)

        ev_tables = [t for t in ev.get("tables", []) if t in base_tables]
        for t in ev_tables:
            table_set.add(t)
            counts[(t, qid)] += 1
            times[(t, qid)] += ev.get("execution_ms", 0.0)

    tables = sorted(table_set)
    qids = sorted(qid_set)

    count_mat = np.zeros((len(tables), len(qids)), dtype=float)
    time_mat = np.zeros((len(tables), len(qids)), dtype=float)

    for (t, qid), c in counts.items():
        if t not in tables or qid not in qids:
            continue
        i = tables.index(t)
        j = qids.index(qid)
        count_mat[i, j] = c
        time_mat[i, j] = times[(t, qid)]

    return tables, qids, count_mat, time_mat


def plot_heatmap(tables, qids, mat, title):
    fig, ax = plt.subplots(
        figsize=(1 + len(qids) * 0.8, 1 + len(tables) * 0.5)
    )
    im = ax.imshow(mat, aspect="auto")

    ax.set_xticks(np.arange(len(qids)))
    ax.set_xticklabels(qids)
    ax.set_yticks(np.arange(len(tables)))
    ax.set_yticklabels(tables)

    plt.setp(
        ax.get_xticklabels(),
        rotation=45,
        ha="right",
        rotation_mode="anchor",
    )

    ax.set_xlabel("Query ID")
    ax.set_ylabel("Base table")
    ax.set_title(title)

    cbar = fig.colorbar(im, ax=ax)
    cbar.ax.set_ylabel("Value", rotation=-90, va="bottom")

    fig.tight_layout()
    plt.show()


def main():
    base_dir = Path(__file__).resolve().parent.parent

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--log",
        type=str,
        default=str(base_dir / "data" / "imdb_log.jsonl"),
    )
    parser.add_argument(
        "--base-tables",
        type=str,
        default=str(base_dir / "data" / "imdb_tables.json"),
    )
    args = parser.parse_args()

    log_path = Path(args.log)
    base_tables_path = Path(args.base_tables)

    events = load_events(log_path)
    base_tables = load_base_tables(base_tables_path)

    tables, qids, count_mat, time_mat = build_matrix(events, base_tables)

    plot_heatmap(tables, qids, count_mat, title="Query–table usage (count)")

    plot_heatmap(tables, qids, time_mat, title="Query–table usage (total ms)")


if __name__ == "__main__":
    main()
