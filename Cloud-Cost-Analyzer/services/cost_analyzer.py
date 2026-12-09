import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "cloud_analyzer.db"


# Database connection
def get_connection():

    return sqlite3.connect(DB_PATH)


# 1. Total Cloud Cost
def get_total_cost():

    conn = get_connection()

    query = """
        SELECT SUM(cost_usd) AS total_cost
        FROM daily_charges
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result.iloc[0]["total_cost"]


# 2. Service-wise Cost Analysis
def get_service_cost():

    conn = get_connection()

    query = """
        SELECT
            s.service_name,
            s.category,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost

        FROM daily_charges dc

        JOIN resources r
            ON dc.resource_id = r.resource_id

        JOIN services s
            ON r.service_id = s.service_id

        GROUP BY s.service_id, s.service_name, s.category

        ORDER BY total_cost DESC
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 3. Daily Cost Analysis
def get_daily_cost():

    conn = get_connection()

    query = """
        SELECT
            usage_date,
            ROUND(SUM(cost_usd), 2) AS daily_cost

        FROM daily_charges

        GROUP BY usage_date

        ORDER BY usage_date
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 4. Peak Usage Analysis
def get_peak_usage():

    conn = get_connection()

    query = """
        SELECT
            usage_date,
            ROUND(AVG(cpu_utilization_pct), 2) AS avg_cpu,
            ROUND(AVG(memory_utilization_pct), 2) AS avg_memory,
            ROUND(SUM(network_in_gb + network_out_gb), 2)
                AS total_network

        FROM daily_charges

        GROUP BY usage_date

        ORDER BY avg_cpu DESC

        LIMIT 10
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 5. Underutilized Resource Detection
def get_underutilized_resources():

    conn = get_connection()

    query = """
        SELECT
            r.resource_id,
            r.resource_name,
            s.service_name,
            r.team,
            r.environment,

            ROUND(AVG(dc.cpu_utilization_pct), 2)
                AS avg_cpu,

            ROUND(AVG(dc.memory_utilization_pct), 2)
                AS avg_memory,

            ROUND(SUM(dc.cost_usd), 2)
                AS total_cost

        FROM resources r

        JOIN services s
            ON r.service_id = s.service_id

        JOIN daily_charges dc
            ON r.resource_id = dc.resource_id

        GROUP BY
            r.resource_id,
            r.resource_name,
            s.service_name,
            r.team,
            r.environment

        HAVING AVG(dc.cpu_utilization_pct) < 30

        ORDER BY total_cost DESC
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 6. Team-wise Cost Analysis
def get_team_cost():

    conn = get_connection()

    query = """
        SELECT
            r.team,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost,
            ROUND(MAX(tb.monthly_budget_usd), 2)
                AS monthly_budget

        FROM resources r

        JOIN daily_charges dc
            ON r.resource_id = dc.resource_id

        LEFT JOIN team_budgets tb
            ON r.team = tb.team

        GROUP BY r.team

        ORDER BY total_cost DESC
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 7. Most Expensive Resource
def get_expensive_resources():

    conn = get_connection()

    query = """
        SELECT
            r.resource_name,
            s.service_name,
            r.team,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost

        FROM resources r

        JOIN services s
            ON r.service_id = s.service_id

        JOIN daily_charges dc
            ON r.resource_id = dc.resource_id

        GROUP BY
            r.resource_id,
            r.resource_name,
            s.service_name,
            r.team

        ORDER BY total_cost DESC

        LIMIT 10
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# Test all SQL analysis functions
if __name__ == "__main__":

    print("\n========== CLOUD COST ANALYSIS ==========")

    print("\n1. TOTAL CLOUD COST")

    print(get_total_cost())

    print("\n2. SERVICE-WISE COST")

    print(get_service_cost())

    print("\n3. DAILY COST")

    print(get_daily_cost())

    print("\n4. PEAK USAGE")

    print(get_peak_usage())

    print("\n5. UNDERUTILIZED RESOURCES")

    print(get_underutilized_resources())

    print("\n6. TEAM-WISE COST")

    print(get_team_cost())

    print("\n7. MOST EXPENSIVE RESOURCES")

    print(get_expensive_resources())

    print("\n=========================================")