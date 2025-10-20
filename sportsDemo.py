#!/usr/bin/env python3
"""
sportsDemo.py
A self-contained SQLite demo for the LIKE/PLAY schema with example queries.

Run:
  python3 sportsDemo.py

Outputs:
  - sports.db (SQLite database)
  - Prints query results to stdout
  - sports.sql (SQL dump of the DB)
"""

import os
import sqlite3
import pandas as pd

DB_PATH = "sports.db"
SQL_DUMP = "sports.sql"

DDL = """
DROP TABLE IF EXISTS "LIKE";
DROP TABLE IF EXISTS PLAY;

CREATE TABLE "LIKE" (
  person TEXT NOT NULL,
  sport  TEXT NOT NULL,
  PRIMARY KEY (person, sport)
);

CREATE TABLE PLAY (
  person TEXT NOT NULL,
  sport  TEXT NOT NULL,
  PRIMARY KEY (person, sport)
);
"""

LIKE_ROWS = [
    ("John", "Tennis"),
    ("John", "Soccer"),
    ("Mary", "Soccer"),
    ("Ali",  "Soccer"),
    ("Zoe",  "Tennis"),
    ("Zoe",  "Basketball")
]

PLAY_ROWS = [
    ("John", "Tennis"),
    ("John", "Soccer"),
    ("John", "Football"),
    ("Mary", "Soccer"),
    ("Mary", "Baseball"),
    ("Ali",  "Tennis"),
    ("Zoe",  "Tennis"),
    ("Mark",  "Tennis"),
    ("Mark",  "Soccer")
]

QUERIES = {
    "1. List the sports that John likes": """
        SELECT sport 
        FROM LIKE 
        WHERE person = 'John';
    """,

    "2. Which sports John does not like": """
        WITH all_sports AS (
          SELECT sport FROM LIKE
          UNION
          SELECT sport FROM PLAY
        )
        SELECT s.sport
        FROM all_sports s
        WHERE NOT EXISTS (
          SELECT 1
          FROM LIKE l
          WHERE l.person = 'John'
            AND l.sport  = s.sport
        );
    """,

    "3. Among the sports that John plays, which ones doesn’t he like?": """
        SELECT DISTINCT p.sport
        FROM PLAY p
        WHERE p.person = 'John'
          AND NOT EXISTS (
            SELECT 1
            FROM LIKE l
            WHERE l.person = 'John'
              AND l.sport  = p.sport
          );
    """,

    "4. List the people who play at least one sport John likes": """
        SELECT DISTINCT p.person
        FROM PLAY p
        WHERE EXISTS (
          SELECT 1
          FROM LIKE l
          WHERE l.person = 'John'
            AND l.sport = p.sport
        );
    """,

    "5. List the people who play at least one sport they like": """
        SELECT DISTINCT p.person
        FROM PLAY p
        JOIN LIKE l
          ON p.person = l.person
         AND p.sport = l.sport;
    """,

    "6. List the people who play at least one of the sports they do not like": """
        SELECT DISTINCT p.person
        FROM PLAY p
        WHERE NOT EXISTS (
          SELECT 1
          FROM LIKE l
          WHERE l.person = p.person 
          AND l.sport = p.sport
        );
    """,

    "7. List the pairs of people who play at least one common sport": """
        SELECT p1.person, p2.person
        FROM PLAY p1
        JOIN PLAY p2
          ON p1.sport = p2.sport
        WHERE p1.person < p2.person;
    """,

    "8. List the people who like all the sports they play": """
        SELECT DISTINCT p.person
        FROM PLAY p
        WHERE NOT EXISTS (
          SELECT 1
          FROM PLAY p2
          WHERE p2.person = p.person
            AND NOT EXISTS (
              SELECT 1
              FROM LIKE l
              WHERE l.person = p.person
                AND l.sport  = p2.sport
            )
        );
    """,

    "9. List the people who play all the sports they like": """
        SELECT DISTINCT l.person
        FROM LIKE l
        WHERE NOT EXISTS (
          SELECT 1
          FROM LIKE l2
          WHERE l2.person = l.person
            AND NOT EXISTS (
              SELECT 1
              FROM PLAY p
              WHERE p.person = l.person
                AND p.sport  = l2.sport
            )
        );
    """,

    "10. List the people who play all the sports John likes": """
        SELECT DISTINCT p.person
        FROM PLAY p
        WHERE NOT EXISTS (
          SELECT 1
          FROM LIKE l2
          WHERE l2.person = 'John'
            AND NOT EXISTS (
              SELECT 1
              FROM PLAY p2
              WHERE p2.person = p.person
                AND p2.sport  = l2.sport
            )
        );
    """
}

def main():
    # Reset DB
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create schema
    cur.executescript(DDL)

    # Seed data
    cur.executemany('INSERT INTO "LIKE"(person, sport) VALUES(?, ?)', LIKE_ROWS)
    cur.executemany('INSERT INTO PLAY(person, sport) VALUES(?, ?)', PLAY_ROWS)
    conn.commit()

    # Run queries and print results
    for title, sql in QUERIES.items():
        print("\n" + title)
        df = pd.read_sql_query(sql, conn)
        print(df.to_string(index=False) if not df.empty else "(no rows)")

    # Dump SQL
    with open(SQL_DUMP, "w") as f:
        for line in conn.iterdump():
            f.write("%s\n" % line)

    print(f"\nSaved DB to: {DB_PATH}")
    print(f"Saved SQL dump to: {SQL_DUMP}")
    conn.close()

if __name__ == "__main__":
    main()
