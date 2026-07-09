import streamlit as st
import requests
import pandas as pd
import plotly.express as px

from datetime import datetime
from Frontend.config import API_URL

# =====================================================
# KPI CARD
# =====================================================

def kpi_card(title, value, icon, color):

    st.markdown(
        f"""
        <div style="
            background:linear-gradient(135deg,{color},#1f2937);
            padding:18px;
            border-radius:18px;
            color:white;
            text-align:center;
            box-shadow:0 8px 18px rgba(0,0,0,.35);
            margin-bottom:15px;
        ">

        <div style="font-size:38px;">
            {icon}
        </div>

        <div style="
            font-size:18px;
            font-weight:bold;
        ">
            {title}
        </div>

        <div style="
            font-size:30px;
            font-weight:bold;
            margin-top:10px;
        ">
            {value}
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

# =====================================================
# TRANSACTION HISTORY
# =====================================================

def transaction_history_page():

    st.title("📜 Transaction History")

    st.caption(
        f"{st.session_state.username} • "
        f"{datetime.now():%d-%m-%Y %I:%M %p}"
    )

    st.info(
        "View and analyze your previous transactions."
    )

    username = st.session_state.username
    role = st.session_state.role
    # =====================================================
    # LOAD DATA
    # =====================================================

    try:

        with st.spinner(
            "Loading transaction history..."
        ):

            if role == "admin":
                response = requests.get(
                    f"{API_URL}/admin/transactions",
                    timeout=10
                )
            else:
                response = requests.get(
                    f"{API_URL}/transactions/{username}",
                    timeout=10
                )

        response.raise_for_status()

        transactions = response.json()

    except requests.exceptions.Timeout:

        st.error(
            "Request timed out."
        )

        return

    except requests.exceptions.ConnectionError:

        st.error(
            "Cannot connect to FastAPI server."
        )

        return

    except requests.exceptions.RequestException:

        st.error(
            "Unable to fetch transaction history."
        )

        return

    if len(transactions) == 0:

        st.info(
            "No transaction history available."
        )

        return

    df = pd.DataFrame(
        transactions
    )

    # =====================================================
    # KPI VALUES
    # =====================================================

    total_transactions = len(df)

    fraud_transactions = (
        df["prediction"] == 1
    ).sum()

    safe_transactions = (
        total_transactions -
        fraud_transactions
    )

    avg_probability = round(
        df["fraud_probability"].mean()*100,
        2
    )

    fraud_rate = round(
        fraud_transactions /
        total_transactions *
        100,
        2
    )

    # =====================================================
    # KPI CARDS
    # =====================================================

    st.subheader(
        "📊 Transaction Overview"
    )

    c1,c2,c3,c4 = st.columns(4)

    with c1:

        kpi_card(
            "Transactions",
            total_transactions,
            "💳",
            "#2563eb"
        )

    with c2:

        kpi_card(
            "Frauds",
            fraud_transactions,
            "🚨",
            "#dc2626"
        )

    with c3:

        kpi_card(
            "Safe",
            safe_transactions,
            "✅",
            "#16a34a"
        )

    with c4:

        kpi_card(
            "Fraud Rate",
            f"{fraud_rate}%",
            "📈",
            "#7c3aed"
        )

    st.divider()

    # =====================================================
    # ANALYTICS
    # =====================================================

    left,right = st.columns([1,2])

    with left:

        st.subheader(
            "🚨 Fraud Distribution"
        )

        pie_df = pd.DataFrame(
            {
                "Category":[
                    "Fraud",
                    "Safe"
                ],
                "Count":[
                    fraud_transactions,
                    safe_transactions
                ]
            }
        )

        fig = px.pie(
            pie_df,
            values="Count",
            names="Category",
            hole=.45,
            color="Category",
            color_discrete_map={
                "Fraud":"#ef4444",
                "Safe":"#22c55e"
            }
        )

        fig.update_layout(
            height=380
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader(
            "📈 Fraud Probability Distribution"
        )

        fig = px.histogram(
            df,
            x="fraud_probability",
            nbins=20,
            title="Fraud Probability Distribution"
        )

        fig.update_layout(
            height=380,
            xaxis_title="Fraud Probability",
            yaxis_title="Transactions"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # =====================================================
    # FILTERS
    # =====================================================
    st.subheader("🔎 Search & Filters")

    c1, c2, c3 = st.columns(3)

    with c1:

        search_id = st.text_input(
            "🔍 Search Transaction ID"
        )

    with c2:

        prediction_filter = st.selectbox(
            "Prediction",
            [
                "All",
                "Fraud",
                "Safe"
            ]
        )

    with c3:

        min_probability = st.slider(
            "Minimum Fraud %",
            0,
            100,
            0
        )

    c4, c5, c6 = st.columns(3)

    with c4:

        min_amount = st.number_input(
            "Minimum Amount",
            min_value=0.0,
            value=0.0
        )

    with c5:

        max_amount = st.number_input(
            "Maximum Amount",
            min_value=0.0,
            value=float(df["transaction_amount"].max())
        )

    with c6:

        sort_option = st.selectbox(
            "Sort By",
            [
                "Newest",
                "Oldest",
                "Highest Amount",
                "Highest Fraud %",
                "Lowest Fraud %"
            ]
        )

    # =====================================================
    # FILTER DATA
    # =====================================================

    filtered_df = df.copy()

    if search_id:

        filtered_df = filtered_df[
            filtered_df["id"]
            .astype(str)
            .str.contains(
                search_id,
                case=False,
                na=False
            )
        ]

    if prediction_filter == "Fraud":

        filtered_df = filtered_df[
            filtered_df["prediction"] == 1
        ]

    elif prediction_filter == "Safe":

        filtered_df = filtered_df[
            filtered_df["prediction"] == 0
        ]

    filtered_df = filtered_df[
        filtered_df["fraud_probability"]
        >= min_probability / 100
    ]

    filtered_df = filtered_df[
        filtered_df["transaction_amount"]
        >= min_amount
    ]

    filtered_df = filtered_df[
        filtered_df["transaction_amount"]
        <= max_amount
    ]

    # =====================================================
    # SORTING
    # =====================================================

    if "transaction_time" in filtered_df.columns:

        filtered_df["transaction_time"] = pd.to_datetime(
            filtered_df["transaction_time"]
        )

    if sort_option == "Newest":

        filtered_df = filtered_df.sort_values(
            "transaction_time",
            ascending=False
        )

    elif sort_option == "Oldest":

        filtered_df = filtered_df.sort_values(
            "transaction_time",
            ascending=True
        )

    elif sort_option == "Highest Amount":

        filtered_df = filtered_df.sort_values(
            "transaction_amount",
            ascending=False
        )

    elif sort_option == "Highest Fraud %":

        filtered_df = filtered_df.sort_values(
            "fraud_probability",
            ascending=False
        )

    elif sort_option == "Lowest Fraud %":

        filtered_df = filtered_df.sort_values(
            "fraud_probability",
            ascending=True
        )
    if filtered_df.empty:
        st.warning("No transactions match the selected filters.")
        return
    # =====================================================
    # TRANSACTION TREND
    # =====================================================

    st.divider()

    st.subheader("📈 Transaction Trend")

    if not filtered_df.empty:

        trend_df = filtered_df.copy()

        trend_df["Date"] = (
            trend_df["transaction_time"]
            .dt.date
        )

        daily_tx = (
            trend_df
            .groupby("Date")
            .size()
            .reset_index(name="Transactions")
        )

        fig = px.line(
            daily_tx,
            x="Date",
            y="Transactions",
            markers=True,
            title="Daily Transactions"
        )

        fig.update_layout(
            height=400
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # =====================================================
    # FORMAT TABLE
    # =====================================================

    filtered_df = filtered_df.copy()

    filtered_df["Fraud %"] = (filtered_df["fraud_probability"] * 100).round(2)

    filtered_df["Prediction"] = (filtered_df["prediction"].map({0: "✅ Safe",1: "🚨 Fraud"}))

    required_columns = [
    "id",
    "transaction_amount",
    "Fraud %",
    "Prediction",
    "transaction_time"
    ]

    missing = [c for c in required_columns if c not in filtered_df.columns]

    if missing:
        st.error(f"Missing columns: {missing}")
        return

    display_df = filtered_df[required_columns]

    display_df = display_df.rename(
        columns={
            "id": "Transaction ID",
            "transaction_amount": "Amount (₹)",
            "transaction_time": "Timestamp"
        }
    )

    st.divider()

    st.subheader("📋 Transaction Records")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
    # =====================================================
    # SUMMARY STATISTICS
    # =====================================================

    st.divider()

    st.subheader("📊 Transaction Summary")

    left, right = st.columns(2)

    with left:

        st.metric(
            "Displayed Transactions",
            len(filtered_df)
        )

        st.metric(
            "Average Fraud Probability",
            f"{filtered_df['Fraud %'].mean():.2f}%"
        )

        st.metric(
            "Fraud Transactions",
            (filtered_df["Prediction"] == "🚨 Fraud").sum()
        )

        st.metric(
            "Safe Transactions",
            (filtered_df["Prediction"] == "✅ Safe").sum()
        )

    with right:

        st.metric(
            "Average Amount",
            f"₹ {filtered_df['transaction_amount'].mean():,.2f}"
        )

        st.metric(
            "Highest Amount",
            f"₹ {filtered_df['transaction_amount'].max():,.2f}"
        )

        st.metric(
            "Lowest Amount",
            f"₹ {filtered_df['transaction_amount'].min():,.2f}"
        )

        st.metric(
            "Total Amount",
            f"₹ {filtered_df['transaction_amount'].sum():,.2f}"
        )

    # =====================================================
    # TOP HIGH RISK TRANSACTIONS
    # =====================================================

    st.divider()

    st.subheader("🚨 Highest Risk Transactions")

    risk_df = filtered_df.sort_values(
        "fraud_probability",
        ascending=False
    ).head(5)

    risk_display = risk_df[
        [
            "id",
            "transaction_amount",
            "Fraud %",
            "Prediction",
            "transaction_time"
        ]
    ].rename(
        columns={
            "id": "Transaction ID",
            "transaction_amount": "Amount (₹)",
            "transaction_time": "Timestamp"
        }
    )

    st.dataframe(
        risk_display,
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # FRAUD VS SAFE CHART
    # =====================================================

    st.divider()

    st.subheader("📊 Fraud vs Safe Transactions")

    summary_df = pd.DataFrame(
        {
            "Category": [
                "Fraud",
                "Safe"
            ],
            "Count": [
                (filtered_df["Prediction"] == "🚨 Fraud").sum(),
                (filtered_df["Prediction"] == "✅ Safe").sum()
            ]
        }
    )

    fig = px.bar(
        summary_df,
        x="Category",
        y="Count",
        color="Category",
        text="Count",
        color_discrete_map={
            "Fraud": "#ef4444",
            "Safe": "#22c55e"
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

    # =====================================================
    # DOWNLOAD REPORT
    # =====================================================

    st.divider()

    col1, col2 = st.columns(2)

    csv = display_df.to_csv(
        index=False
    ).encode("utf-8")

    with col1:

        st.download_button(
            "⬇ Download CSV",
            csv,
            "transaction_history.csv",
            "text/csv",
            use_container_width=True
        )

    from io import BytesIO

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        display_df.to_excel(
            writer,
            index=False
        )

    with col2:

        st.download_button(
            "📄 Download Excel",
            excel_buffer.getvalue(),
            "transaction_history.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    # =====================================================
    # FOOTER
    # =====================================================

    st.divider()

    st.success(
        "✅ Transaction History Loaded Successfully"
    )

    st.caption(
        f"Last Updated : {datetime.now():%d-%m-%Y %I:%M:%S %p}"
    )