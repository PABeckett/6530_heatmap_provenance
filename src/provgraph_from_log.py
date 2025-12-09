import json
from pathlib import Path
from collections import defaultdict
import argparse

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


def build_provenance(events, base_tables: set[str]):

    sql_to_qid = {sql.strip(): qid for qid, times, sql in QUERIES}

    tables = set()
    queries = {}
    edge_counts = defaultdict(int)

    for idx, ev in enumerate(events):
        sql = ev.get("sql", "").strip()
        qid = sql_to_qid.get(sql, f"Q{idx}")  # fallback if something is off

        if qid not in queries:
            queries[qid] = {
                "id": qid,
                "sql": sql,
                "rows_total": 0,
                "time_total_ms": 0.0,
                "count": 0,
            }

        queries[qid]["rows_total"] += ev.get("rows_returned", 0)
        queries[qid]["time_total_ms"] += ev.get("execution_ms", 0.0)
        queries[qid]["count"] += 1

        ev_tables = [t for t in ev.get("tables", []) if t in base_tables]
        for t in ev_tables:
            tables.add(t)
            edge_counts[(t, qid)] += 1

    return (
        sorted(tables),
        list(sorted(queries.values(), key=lambda q: q["id"])),
        edge_counts,
    )


def draw_graph(tables, queries, edge_counts):

    fig, ax = plt.subplots(
        figsize=(8, 0.5 * max(len(tables), len(queries)) + 2)
    )

    q_ids = [q["id"] for q in queries]
    q_pos = {qid: i for i, qid in enumerate(q_ids)}
    t_pos = {t: i for i, t in enumerate(tables)}

    for qid, y in q_pos.items():
        ax.scatter(0, y, s=80)
        ax.text(-0.05, y, qid, ha="right", va="center")

    for t, y in t_pos.items():
        ax.scatter(1, y, s=80)
        ax.text(1.05, y, t, ha="left", va="center")

    max_count = max(edge_counts.values()) if edge_counts else 1

    for (t, qid), count in edge_counts.items():
        x1, y1 = 0, q_pos[qid]
        x2, y2 = 1, t_pos[t]
        lw = 0.5 + 3.5 * (count / max_count)
        ax.plot([x1, x2], [y1, y2], linewidth=lw)

    ax.set_xlim(-0.5, 1.5)
    all_y = list(q_pos.values()) + list(t_pos.values())
    if all_y:
        ymin, ymax = min(all_y) - 1, max(all_y) + 1
    else:
        ymin, ymax = -1, 1
    ax.set_ylim(ymin, ymax)

    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Query–table provenance (thicker lines = more uses)")

    plt.tight_layout()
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

    tables, queries, edges = build_provenance(events, base_tables)

    draw_graph(tables, queries, edges)

if __name__ == "__main__":
    main()
