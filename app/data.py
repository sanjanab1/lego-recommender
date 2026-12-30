import sqlite3
import pandas as pd 

def load_sets(conn: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql("SELECT * FROM sets", conn).set_index("set_num")


def load_votes(conn: sqlite3.Connection) -> pd.DataFrame:
    """All votes in order, skipping any whose sets were later removed from the catalog."""
    return pd.read_sql(
        """
        SELECT c.winner, c.loser
        FROM comparisons c
        JOIN sets w ON w.set_num = c.winner
        JOIN sets l ON l.set_num = c.loser
        ORDER BY c.id
        """,
        conn,
    )