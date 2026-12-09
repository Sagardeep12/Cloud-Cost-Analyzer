import sqlite3
import pandas as pd
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "cloud_analyzer.db"


# Database connection
def get_connection():
    return sqlite3.connect(DB_PATH)


# 1. Identify Underutilized Resources
def get_underutilized_resources():

    conn = get_connection()

    query = """
        SELECT
            r.resource_id,
            r.resource_name,
            s.service_name,
            r.team,
            r.resource_status,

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
            r.resource_status

        HAVING AVG(dc.cpu_utilization_pct) < 30

        ORDER BY total_cost DESC
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 2. Generate Cost Saving Recommendations
def generate_recommendations():

    resources = get_underutilized_resources()

    recommendations = []

    for _, row in resources.iterrows():

        cpu = row["avg_cpu"]
        cost = row["total_cost"]
        status = row["resource_status"]

        if status == "idle":

            suggestion = (
                "Check whether this resource is still required. "
                "Consider stopping or removing it after approval."
            )

            saving_percentage = 50

        elif cpu < 15:

            suggestion = (
                "Very low CPU utilization. "
                "Consider downsizing the resource."
            )

            saving_percentage = 25

        else:

            suggestion = (
                "Low CPU utilization. "
                "Consider selecting a smaller resource configuration."
            )

            saving_percentage = 15

        estimated_saving = round(
            cost * saving_percentage / 100, 2
        )

        recommendations.append({

            "Resource": row["resource_name"],

            "Service": row["service_name"],

            "Team": row["team"],

            "CPU Usage (%)": cpu,

            "Memory Usage (%)": row["avg_memory"],

            "Current Cost ($)": cost,

            "Recommendation": suggestion,

            "Estimated Savings ($)": estimated_saving

        })

    return pd.DataFrame(recommendations)


# 3. Calculate Total Potential Savings
def get_total_potential_savings():

    recommendations = generate_recommendations()

    if recommendations.empty:
        return 0

    return round(
        recommendations["Estimated Savings ($)"].sum(),
        2
    )


# 4. Identify High Cost Services
def get_expensive_services():

    conn = get_connection()

    query = """
        SELECT
            s.service_name,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost

        FROM daily_charges dc

        JOIN resources r
            ON dc.resource_id = r.resource_id

        JOIN services s
            ON r.service_id = s.service_id

        GROUP BY s.service_name

        ORDER BY total_cost DESC

        LIMIT 5
    """

    result = pd.read_sql_query(query, conn)

    conn.close()

    return result


# 5. Generate Optimization Summary
def get_optimization_summary():

    recommendations = generate_recommendations()

    total_resources = len(recommendations)

    total_savings = get_total_potential_savings()

    print("\n========== OPTIMIZATION SUMMARY ==========")

    print("Underutilized Resources:", total_resources)

    print("Estimated Potential Savings: $", total_savings)

    print("\n==========================================")

    return {
        "underutilized_resources": total_resources,
        "estimated_savings": total_savings
    }


# 6. Test Recommendation Engine
if __name__ == "__main__":

    print("\n========== COST OPTIMIZATION ==========")

    print("\n1. UNDERUTILIZED RESOURCES")

    print(get_underutilized_resources())

    print("\n2. COST SAVING RECOMMENDATIONS")

    print(generate_recommendations().to_string(index=False))

    print("\n3. TOTAL POTENTIAL SAVINGS")

    print("$", get_total_potential_savings())

    print("\n4. MOST EXPENSIVE SERVICES")

    print(get_expensive_services())

    print("\n5. OPTIMIZATION SUMMARY")

    get_optimization_summary()

    print("\nCOST OPTIMIZATION COMPLETED!")