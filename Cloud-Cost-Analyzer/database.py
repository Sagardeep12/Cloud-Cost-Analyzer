import sqlite3
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "cloud_analyzer.db"


# 1. Connect to SQLite database
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# 2. Create database tables
def create_tables(conn):

    cursor = conn.cursor()

    # Billing Accounts Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing_accounts (
            account_id INTEGER PRIMARY KEY,
            account_name TEXT,
            provider TEXT,
            billing_currency TEXT
        )
    """)

    # Services Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS services (
            service_id INTEGER PRIMARY KEY,
            category TEXT,
            service_name TEXT,
            usage_unit TEXT
        )
    """)

    # Resources Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resources (
            resource_id INTEGER PRIMARY KEY,
            account_id INTEGER,
            service_id INTEGER,
            resource_name TEXT,
            region TEXT,
            team TEXT,
            environment TEXT,
            daily_rate_usd REAL,
            resource_status TEXT,

            FOREIGN KEY (account_id)
                REFERENCES billing_accounts(account_id),

            FOREIGN KEY (service_id)
                REFERENCES services(service_id)
        )
    """)

    # Daily Charges Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_charges (
            charge_id INTEGER PRIMARY KEY,
            resource_id INTEGER,
            usage_date TEXT,
            usage_quantity REAL,
            usage_factor REAL,
            cpu_utilization_pct REAL,
            memory_utilization_pct REAL,
            network_in_gb REAL,
            network_out_gb REAL,
            cost_usd REAL,

            FOREIGN KEY (resource_id)
                REFERENCES resources(resource_id)
        )
    """)

    # Team Budgets Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_budgets (
            budget_id INTEGER PRIMARY KEY,
            team TEXT,
            monthly_budget_usd REAL
        )
    """)

    conn.commit()

    print("All database tables created successfully!")


# 3. Import CSV files into SQLite
def import_csv(conn):

    datasets = {
        "billing_accounts": "billing_accounts.csv",
        "services": "services.csv",
        "resources": "resources.csv",
        "daily_charges": "daily_charges.csv",
        "team_budgets": "team_budgets.csv"
    }

    cursor = conn.cursor()

    # Clear old records in foreign-key-safe order
    cursor.execute("DELETE FROM daily_charges")
    cursor.execute("DELETE FROM resources")
    cursor.execute("DELETE FROM team_budgets")
    cursor.execute("DELETE FROM services")
    cursor.execute("DELETE FROM billing_accounts")

    for table, filename in datasets.items():

        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing dataset: {filename}"
            )

        df = pd.read_csv(file_path)

        df.to_sql(
            table,
            conn,
            if_exists="append",
            index=False
        )

        print(
            f"{filename} imported successfully: "
            f"{len(df)} records"
        )

    conn.commit()

    print("\nAll CSV datasets imported successfully!")


# 4. Verify database records
def verify_database(conn):

    tables = [
        "billing_accounts",
        "services",
        "resources",
        "daily_charges",
        "team_budgets"
    ]

    print("\n========== DATABASE REPORT ==========")

    for table in tables:

        result = pd.read_sql_query(
            f"SELECT COUNT(*) AS total FROM {table}",
            conn
        )

        count = result.iloc[0]["total"]

        print(f"{table}: {count} records")

    print("=====================================")


# 5. Main function
def main():

    conn = get_connection()

    try:

        print("\nConnecting to database...")

        create_tables(conn)

        print("\nImporting datasets...")

        import_csv(conn)

        print("\nVerifying database...")

        verify_database(conn)

        print("\nDATABASE SETUP COMPLETED SUCCESSFULLY!")

    except Exception as error:

        conn.rollback()

        print("\nERROR:", error)

    finally:

        conn.close()


# Execute program
if __name__ == "__main__":
    main()