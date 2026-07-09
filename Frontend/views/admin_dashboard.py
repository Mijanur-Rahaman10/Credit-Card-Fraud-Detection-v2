import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import datetime
from Frontend.config import API_URL


# =====================================================
# KPI CARD
# =====================================================

def kpi_card(title, value, icon, color):

    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg,{color},#1f2937);
            padding:20px;
            border-radius:18px;
            text-align:center;
            color:white;
            box-shadow:0 8px 20px rgba(0,0,0,.35);
            margin-bottom:15px;
        ">

        <div style="font-size:42px;">
            {icon}
        </div>

        <div style="
            font-size:18px;
            font-weight:bold;
            margin-top:8px;
        ">
            {title}
        </div>

        <div style="
            font-size:34px;
            font-weight:bold;
            margin-top:10px;
        ">
            {value}
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )
    st.caption(
    f"Last Updated: {datetime.now():%d-%m-%Y %I:%M:%S %p}"
)


# =====================================================
# ADMIN DASHBOARD
# =====================================================

def admin_dashboard_page():

    # ==============================================
    # SECURITY
    # ==============================================

    if (
        "role" not in st.session_state
        or st.session_state.role != "admin"
    ):

        st.error("Access Denied.")
        st.stop()

    # ==============================================
    # CSS
    # ==============================================

    st.markdown(
        """
        <style>

        .block-container{
            padding-top:1rem;
        }

        [data-testid="stMetric"]{
            border-radius:12px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # ==============================================
    # HEADER
    # ==============================================

    col1,col2=st.columns([8,1])

    with col1:
        st.title("🛡 Credit Card Fraud Admin Dashboard")

    with col2:

        if st.button("🔄 Refresh"):
            st.rerun()

    st.divider()

    # ==============================================
    # LOAD STATS
    # ==============================================

    try:

        with st.spinner("Loading Dashboard..."):

            stats_response=requests.get(
                f"{API_URL}/admin/stats",
                timeout=10
            )

        stats_response.raise_for_status()

        stats=stats_response.json()

    except requests.exceptions.Timeout:

        st.error("Server timeout.")
        return

    except requests.exceptions.ConnectionError:

        st.error("Cannot connect to FastAPI Server.")
        return

    except requests.exceptions.RequestException:

        st.error("Unable to load dashboard.")
        return

    # ==============================================
    # KPI
    # ==============================================

    st.subheader("📈 System Overview")

    c1,c2,c3=st.columns(3)
    c4,c5,c6=st.columns(3)

    with c1:
        kpi_card(
            "Users",
            stats.get("total_users",0),
            "👥",
            "#2563eb"
        )

    with c2:
        kpi_card(
            "Transactions",
            stats.get("total_transactions",0),
            "💳",
            "#7c3aed"
        )

    with c3:
        kpi_card(
            "Frauds",
            stats.get("fraud_transactions",0),
            "🚨",
            "#dc2626"
        )

    with c4:
        kpi_card(
            "Safe",
            stats.get("safe_transactions",0),
            "✅",
            "#16a34a"
        )

    with c5:
        kpi_card(
            "Alerts",
            stats.get("alerts_sent",0),
            "📧",
            "#ea580c"
        )

    with c6:
        kpi_card(
            "Fraud Rate",
            f"{stats.get('fraud_rate',0)}%",
            "📊",
            "#0891b2"
        )

    st.divider()

    # ==============================================
    # MODEL METRICS
    # ==============================================

    st.subheader("🤖 Model Performance")

    try:

        with st.spinner("Loading Model Metrics..."):

            response=requests.get(
                f"{API_URL}/model-metrics",
                timeout=10
            )

        response.raise_for_status()

        metrics=response.json()

        m1,m2,m3,m4=st.columns(4)

        m1.metric(
            "Accuracy",
            f"{metrics.get('accuracy',0)*100:.2f}%"
        )

        m2.metric(
            "Precision",
            f"{metrics.get('precision_score',0)*100:.2f}%"
        )

        m3.metric(
            "Recall",
            f"{metrics.get('recall_score',0)*100:.2f}%"
        )

        m4.metric(
            "F1 Score",
            f"{metrics.get('f1_score',0)*100:.2f}%"
        )

    except Exception:

        st.warning("Unable to load model metrics.")

    st.divider()
    
    st.subheader("🎯 Current Fraud Rate")

#-----------------------------
#   fraud probability gauge
#-----------------------------
    fraud_rate = stats.get("fraud_rate", 0)

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=fraud_rate,
            number={"suffix": "%"},
            title={"text": "Fraud Rate"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "red"},
                "steps": [
                    {"range": [0, 20], "color": "green"},
                    {"range": [20, 50], "color": "orange"},
                    {"range": [50, 100], "color": "red"}
                ]
            }
        )
    )

    fig.update_layout(height=350)

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    # ==============================================
    # FRAUD DISTRIBUTION
    # ==============================================

    st.subheader("🚨 Fraud Distribution")

    fraud_count = stats.get("fraud_transactions", 0)
    safe_count = stats.get("safe_transactions", 0)

    col1, col2 = st.columns([1, 2])

    with col1:

        st.metric(
            "Fraud Transactions",
            fraud_count
        )

        st.metric(
            "Safe Transactions",
            safe_count
        )

        st.metric(
            "Fraud Rate",
            f"{stats.get('fraud_rate', 0)}%"
        )

    with col2:

        if fraud_count + safe_count == 0:

            st.info("No transaction data available.")

        else:

            pie_df = pd.DataFrame(
                {
                    "Category": [
                        "Fraud",
                        "Safe"
                    ],
                    "Transactions": [
                        fraud_count,
                        safe_count
                    ]
                }
            )

            fig = px.pie(
                pie_df,
                values="Transactions",
                names="Category",
                hole=0.45,
                color="Category",
                color_discrete_map={
                    "Fraud": "#ef4444",
                    "Safe": "#22c55e"
                }
            )

            fig.update_traces(
                textinfo="percent+label",
                pull=[0.08, 0]
            )

            fig.update_layout(
                height=400,
                showlegend=True,
                margin=dict(
                    l=20,
                    r=20,
                    t=30,
                    b=20
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # ==============================================
    # RECENT TRANSACTIONS
    # ==============================================

    st.subheader("📜 Recent Transactions")

    try:

        with st.spinner("Loading Transactions..."):

            tx_response = requests.get(
                f"{API_URL}/admin/transactions",
                timeout=10
            )

        tx_response.raise_for_status()

        transactions = tx_response.json()

    except requests.exceptions.Timeout:

        st.error("Transaction request timed out.")
        return

    except requests.exceptions.ConnectionError:

        st.error("Cannot connect to FastAPI server.")
        return

    except requests.exceptions.RequestException:

        st.error("Unable to load transactions.")
        return

    if len(transactions) == 0:

        st.info("No transactions found.")

        return

    df = pd.DataFrame(transactions)

    # ==============================================
    # SEARCH & FILTER
    # ==============================================

    st.subheader("🔍 Search & Filter")

    s1, s2 = st.columns(2)

    with s1:

        search_user = st.text_input(
            "Search Username"
        )

    with s2:

        show_fraud = st.checkbox(
            "Show Fraud Only"
        )

    # ==============================================
    # FORMAT DATA
    # ==============================================

    if "fraud_probability" in df.columns:

        df["fraud_probability"] = (
            df["fraud_probability"] * 100
        ).round(2)

    df.rename(
        columns={
            "id": "Transaction ID",
            "username": "User",
            "transaction_amount": "Amount",
            "fraud_probability": "Fraud %",
            "prediction": "Prediction",
            "transaction_time": "Timestamp"
        },
        inplace=True
    )

    if "Timestamp" in df.columns:

        df["Timestamp"] = pd.to_datetime(
            df["Timestamp"]
        )

        df = df.sort_values(
            "Timestamp",
            ascending=False
        )

    # ==============================================
    # SEARCH
    # ==============================================

    if search_user:

        df = df[
            df["User"]
            .astype(str)
            .str.contains(
                search_user,
                case=False,
                na=False
            )
        ]

    # ==============================================
    # FRAUD FILTER
    # ==============================================

    if show_fraud:

        df = df[
            df["Prediction"] == 1
        ]

    st.divider()

    # ==============================================
    # TREND CHART
    # ==============================================

    st.subheader("📈 Daily Transaction Trend")

    if not df.empty:

        trend_df = df.copy()

        trend_df["Date"] = (
            trend_df["Timestamp"].dt.date
        )

        daily_tx = (
            trend_df
            .groupby("Date")
            .size()
            .sort_index()
        )

        st.line_chart(
            daily_tx,
            use_container_width=True
        )

    else:

        st.warning(
            "No data available after filtering."
        )

    st.divider()
    # ==============================================
    # TRANSACTION TABLE
    # ==============================================

    st.subheader("📋 Transaction Records")

    if not df.empty:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No transactions available.")

    st.divider()
    
    st.subheader("📊 Fraud Prediction Breakdown")
    if "Prediction" in df.columns:

        prediction_df = pd.DataFrame(
            {
                "Prediction": [
                    "Safe",
                    "Fraud"
                ],
                "Count": [
                    (df["Prediction"] == 0).sum(),
                    (df["Prediction"] == 1).sum()
                ]
            }
        )

        fig = px.bar(
        prediction_df,
        x="Prediction",
        y="Count",
        color="Prediction",
        text="Count",
        color_discrete_map={
            "Fraud":"#ef4444",
            "Safe":"#22c55e"
        }
        )

        fig.update_traces(
            textposition="outside"
        )

        fig.update_layout(
            showlegend=False,
            height=420
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ==============================================
    # SUMMARY STATISTICS
    # ==============================================

    st.subheader("📊 Transaction Summary")

    left, right = st.columns(2)

    with left:

        st.write("**Overview**")

        st.write(f"• Total Transactions : **{len(df)}**")

        if "Prediction" in df.columns:

            frauds = int((df["Prediction"] == 1).sum())
            safe = int((df["Prediction"] == 0).sum())

            st.write(f"• Fraud Transactions : **{frauds}**")
            st.write(f"• Safe Transactions : **{safe}**")

        if "Amount" in df.columns:

            st.write(
                f"• Total Amount : **₹ {df['Amount'].sum():,.2f}**"
            )

            st.write(
                f"• Average Amount : **₹ {df['Amount'].mean():,.2f}**"
            )

            st.write(
                f"• Maximum Amount : **₹ {df['Amount'].max():,.2f}**"
            )

    with right:

        if "Amount" in df.columns:

            st.write("**Transaction Amount Distribution**")

            fig = px.histogram(
            df,
            x="Amount",
            nbins=25,
            title="Transaction Amount Distribution"
            )

            fig.update_layout(
                height=400,
                xaxis_title="Amount",
                yaxis_title="Frequency"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # ==============================================
    # DOWNLOAD REPORT
    # ==============================================

    st.subheader("📥 Export Report")

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    filename = (
        f"admin_report_"
        f"{datetime.now():%Y%m%d_%H%M%S}.csv"
    )

    st.download_button(
        label="⬇ Download CSV Report",
        data=csv,
        file_name=filename,
        mime="text/csv",
        use_container_width=True
    )

    st.divider()

    # ==============================================
    # FOOTER
    # ==============================================

    st.success(
        "✅ Admin Dashboard Loaded Successfully"
    )

    st.caption(
        "Credit Card Fraud Detection System | "
        "Final Year Project | Developed using "
        "Streamlit + FastAPI + Machine Learning"
    )