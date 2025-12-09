import sqlite3
import pandas as pd
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir / "data" / "iris_dataset.csv"
    db_path  = base_dir / "data" / "iris.db"

    print('reading')
    df = pd.read_csv(csv_path)

    conn = sqlite3.connect(db_path)
    print('building')

    df.to_sql(
        name="iris",
        con=conn,
        if_exists="replace",
        index=False
    )

    conn.close()
    print('done')

    #should work for most if not all databases, just change the name


if __name__ == "__main__":
    main()
