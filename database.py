import sqlite3
import pandas as pd

# Connect to database
def connect_db():
    conn = sqlite3.connect("production.db")
    return conn


# Create production table
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS production (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            machine TEXT NOT NULL,
            total_produced INTEGER NOT NULL,
            rejected INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quality_rejections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            machine TEXT NOT NULL,
            reason TEXT NOT NULL,
            rejected_count INTEGER NOT NULL
        )
    """)
# Create machine maintenance table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine TEXT NOT NULL,
            last_service_date TEXT NOT NULL,
            next_service_date TEXT NOT NULL,
            breakdown_details TEXT
        )
    """)
    conn.commit()
    conn.close()


# Insert production details
def insert_production(date, machine, total_produced, rejected):

    if total_produced < 0 or rejected < 0:
        raise ValueError("Production values cannot be negative.")

    if rejected > total_produced:
        raise ValueError("Rejected pieces cannot exceed total production.")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO production
        (date, machine, total_produced, rejected)
        VALUES (?, ?, ?, ?)
    """, (date, machine, total_produced, rejected))

    conn.commit()
    conn.close()


# Retrieve production records
def get_production():
    conn = connect_db()

    df = pd.read_sql_query(
        "SELECT * FROM production ORDER BY date",
        conn
    )

    conn.close()
    return df
# Insert quality rejection details
def insert_quality_rejection(date, machine, reason, rejected_count):

    if rejected_count <= 0:
        raise ValueError("Rejected count must be greater than zero.")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quality_rejections
        (date, machine, reason, rejected_count)
        VALUES (?, ?, ?, ?)
    """, (date, machine, reason, rejected_count))

    conn.commit()
    conn.close()


# Retrieve quality rejection records
def get_quality_rejections():
    conn = connect_db()

    df = pd.read_sql_query(
        "SELECT * FROM quality_rejections ORDER BY date",
        conn
    )

    conn.close()
    return df
# Insert machine maintenance details
def insert_maintenance(machine, last_service_date, next_service_date, breakdown_details):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO maintenance
        (machine, last_service_date, next_service_date, breakdown_details)
        VALUES (?, ?, ?, ?)
    """, (machine, last_service_date, next_service_date, breakdown_details))

    conn.commit()
    conn.close()


# Retrieve maintenance records
def get_maintenance():

    conn = connect_db()

    df = pd.read_sql_query(
        "SELECT * FROM maintenance ORDER BY next_service_date",
        conn
    )

    conn.close()
    return df
