"""Make a synthetic ROS 2 SQLite-format segment for the audit demo."""
from contextlib import closing
import sqlite3
import sys


def make_bag(path):
    with open(path, "xb"):
        pass
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE topics (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
            CREATE TABLE messages (
                id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL,
                timestamp INTEGER NOT NULL, data BLOB NOT NULL
            );
            INSERT INTO topics VALUES (1, '/camera'), (2, '/touch');
        """)
        for topic, times in [(1, [0, 33, 66, 99]), (2, [2, 31, 100])]:
            db.executemany(
                "INSERT INTO messages(topic_id, timestamp, data) VALUES (?, ?, ?)",
                [(topic, ms * 1_000_000, b"") for ms in times],
            )


if __name__ == "__main__":
    make_bag(sys.argv[1])
