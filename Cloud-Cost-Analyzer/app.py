import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import tempfile

from pathlib import Path

from services.cost_analyzer import (
    get_total_cost,
    get_service_cost,
    get_daily_cost,
    get_peak_usage,
    get_underutilized_resources,
    get_team_cost,
    get_expensive_resources
)

from services.recommendations import (
    generate_recommendations,
    get_total_potential_savings
)

from reports.report_generator import generate_pdf_report


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Cloud Cost Analyzer",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cloud_analyzer.db"


def get_data(query):

    conn = sqlite3.connect(DB_PATH)

    try:
        return pd.read_sql_query(query, conn)

    finally:
        conn.close()


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
}

h1 {
    color: #172554;
    font-weight: 700;
}

h2, h3 {
    color: #1e293b;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 5px rgba(0,0,0,0.04);
}

[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: white;
}

.stDownloadButton button {
    border-radius: 8px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("☁️ CLOUD ANALYZER")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Cost Analysis",
        "Usage Monitoring",
        "Optimization",
        "Team Budgets",
        "Reports"
    ]
)

st.sidebar.markdown("---")

st.sidebar.info(
    "Cloud Usage and Cost Analyzer\n\n"
    "Academic Project | 2026"
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("☁️ Cloud Usage & Cost Analyzer")

    st.write(
        "Monitor cloud expenditure, resource utilization "
        "and cost optimization opportunities."
    )

    total_cost = get_total_cost()

    if pd.isna(total_cost):
        total_cost = 0

    savings = get_total_potential_savings()

    underutilized = get_underutilized_resources()

    service_data = get_service_cost()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Cloud Cost",
        f"${total_cost:,.2f}"
    )

    col2.metric(
        "Potential Savings",
        f"${savings:,.2f}"
    )

    col3.metric(
        "Cloud Services",
        len(service_data)
    )

    col4.metric(
        "Underutilized Resources",
        len(underutilized)
    )

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.subheader("Service-wise Cloud Cost")

        if not service_data.empty:

            fig = px.pie(
                service_data,
                names="service_name",
                values="total_cost",
                hole=0.45,
                title="Cloud Cost Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with right:

        st.subheader("Daily Cloud Expenditure")

        daily = get_daily_cost()

        if not daily.empty:

            fig = px.line(
                daily,
                x="usage_date",
                y="daily_cost",
                markers=True,
                title="Daily Expenditure Trend"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.markdown("---")

    st.subheader("Top Expensive Resources")

    st.dataframe(
        get_expensive_resources(),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# COST ANALYSIS
# ==========================================

elif page == "Cost Analysis":

    st.title("💰 Cloud Cost Analysis")

    service_data = get_service_cost()

    st.subheader("Service-wise Expenditure")

    st.dataframe(
        service_data,
        use_container_width=True,
        hide_index=True
    )

    if not service_data.empty:

        fig = px.bar(
            service_data,
            x="service_name",
            y="total_cost",
            color="category",
            title="Cloud Service Cost Comparison",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.markdown("---")

    st.subheader("Daily Expenditure")

    daily = get_daily_cost()

    if not daily.empty:

        fig = px.area(
            daily,
            x="usage_date",
            y="daily_cost",
            title="Daily Cloud Cost Trend"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==========================================
# USAGE MONITORING
# ==========================================

elif page == "Usage Monitoring":

    st.title("📊 Resource Usage Monitoring")

    peak = get_peak_usage()

    st.subheader("Peak Usage Analysis")

    st.dataframe(
        peak,
        use_container_width=True,
        hide_index=True
    )

    if not peak.empty:

        fig = px.bar(
            peak,
            x="usage_date",
            y="avg_cpu",
            title="Average CPU Utilization",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        fig = px.bar(
            peak,
            x="usage_date",
            y="avg_memory",
            title="Average Memory Utilization",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        fig = px.bar(
            peak,
            x="usage_date",
            y="total_network",
            title="Network Usage",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==========================================
# COST OPTIMIZATION
# ==========================================

elif page == "Optimization":

    st.title("🎯 Cloud Cost Optimization")

    recommendations = generate_recommendations()

    savings = get_total_potential_savings()

    col1, col2 = st.columns(2)

    col1.metric(
        "Potential Cost Savings",
        f"${savings:,.2f}"
    )

    col2.metric(
        "Optimization Opportunities",
        len(recommendations)
    )

    st.markdown("---")

    st.subheader("Cost Saving Recommendations")

    if not recommendations.empty:

        st.dataframe(
            recommendations,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No underutilized resources detected."
        )

    st.markdown("---")

    st.subheader("Service Cost Overview")

    st.dataframe(
        get_service_cost().head(5),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Savings are estimates based on sample utilization "
        "and assumed optimization percentages."
    )


# ==========================================
# TEAM BUDGET ANALYSIS
# ==========================================

elif page == "Team Budgets":

    st.title("👥 Team Budget Analysis")

    team_data = get_team_cost()

    st.dataframe(
        team_data,
        use_container_width=True,
        hide_index=True
    )

    if not team_data.empty:

        fig = px.bar(
            team_data,
            x="team",
            y=["total_cost", "monthly_budget"],
            barmode="group",
            title="Team Expenditure vs Budget"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Budget Status")

        team_data["budget_status"] = team_data.apply(
            lambda row:
                "Over Budget"
                if row["total_cost"] > row["monthly_budget"]
                else "Within Budget",
            axis=1
        )

        st.dataframe(
            team_data,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# REPORT GENERATION
# ==========================================

elif page == "Reports":

    st.title("📄 Cloud Cost Reports")

    st.write(
        "Generate and download detailed cloud expenditure "
        "and optimization reports."
    )

    st.markdown("---")

    service_data = get_service_cost()

    daily_data = get_daily_cost()

    recommendations = generate_recommendations()

    st.subheader("CSV Reports")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="📥 Download Service Cost Report",
            data=service_data.to_csv(index=False),
            file_name="service_cost_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            label="📥 Download Daily Cost Report",
            data=daily_data.to_csv(index=False),
            file_name="daily_cost_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.download_button(
        label="📥 Download Optimization Report",
        data=recommendations.to_csv(index=False),
        file_name="optimization_report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("PDF Report Generation")

    st.write(
        "Generate a detailed PDF containing cloud expenditure, "
        "service-wise analysis and resource optimization details."
    )

    if st.button(
        "📄 Generate PDF Report",
        use_container_width=True
    ):

        try:

            with tempfile.TemporaryDirectory() as temp_dir:

                pdf_path = (
                    Path(temp_dir) /
                    "cloud_cost_analysis_report.pdf"
                )

                generate_pdf_report(pdf_path)

                pdf_bytes = pdf_path.read_bytes()

            st.success(
                "PDF report generated successfully!"
            )

            st.download_button(
                label="⬇️ Download PDF Report",
                data=pdf_bytes,
                file_name="cloud_cost_analysis_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as error:

            st.error(
                f"PDF generation failed: {error}"
            )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Cloud Usage and Cost Analyzer | "
    "Python • SQLite • SQL • Streamlit • Pandas • Plotly"
)

st.caption(
    "Academic Project | Uses synthetic cloud usage data"
)