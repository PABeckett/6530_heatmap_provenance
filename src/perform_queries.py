import sqlite3
from pathlib import Path
from sql_wrapper import SQLWrapper


def main():
    base_dir = Path(__file__).resolve().parent.parent
    db_path = base_dir / "data" / "iris.db"

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    wrap = SQLWrapper(db_path)

    print('dummy query')
    cur.execute('SELECT COUNT(*) FROM iris;')
    print(cur.fetchone())

    print('dummy wrapper query')
    result = wrap.execute('SELECT COUNT(*) FROM iris;')
    print(result)

    cur.close()
    wrap.close()

if __name__ == "__main__":
    main()
