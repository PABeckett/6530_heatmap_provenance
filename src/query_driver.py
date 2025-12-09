import argparse
from pathlib import Path

from .queries import QUERIES
from sql_wrapper import SQLWrapper

base_dir = Path(__file__).resolve().parent.parent


def run_all(db_path: Path, log_path: Path):

    # remove old log file
    log_path.unlink(missing_ok=True)

    wrap = SQLWrapper(db_path, log_path)

    for qid, times, sql in QUERIES:
        for i in range(times):
            wrap.execute(sql, fetch=True)

    wrap.close()

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--db",
        type=str,
        default=str(base_dir / "data" / "imdb_no_idx.db"),
    )
    parser.add_argument(
        "--log",
        type=str,
        default=str(base_dir / "data" / "imdb_log.jsonl"),
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run_all(Path(args.db), Path(args.log))
