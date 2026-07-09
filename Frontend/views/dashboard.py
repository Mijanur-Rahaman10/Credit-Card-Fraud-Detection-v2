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
            background:linear-gradient(135deg,{color},#1f2937);
            padding:20px;
            border-radius:18px;
            color:white;
            text-align:center;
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
            margin-top:12px;
        ">
            {value}
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# DASHBOARD
# =====================================================

def dashboard_page():

    st.markdown(
        """
        <style>

        .block-container{
            padding-top:1rem;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    st.title("🏦 Credit Card Fraud Detection Dashboard")

    st.caption(
        f"Logged in as **{st.session_state.username}** | "
        f"{datetime.now():%d-%m-%Y %I:%M %p}"
    )

    st.info(
        "Monitor transactions and detect fraud using Machine Learning."
    )

    # =====================================================
    # USER TRANSACTION STATS
    # =====================================================

    total_txn = 0
    fraud_txn = 0
    safe_txn = 0

    try:

        with st.spinner("Loading Dashboard..."):

            response = requests.get(
                f"{API_URL}/transactions/{st.session_state.username}",
                timeout=10
            )

        response.raise_for_status()

        transactions = response.json()

        total_txn = len(transactions)

        fraud_txn = sum(
            1 for tx in transactions
            if tx["prediction"] == 1
        )

        safe_txn = total_txn - fraud_txn

    except requests.exceptions.Timeout:

        st.error("Server timeout.")

    except requests.exceptions.ConnectionError:

        st.error("Cannot connect to FastAPI server.")

    except requests.exceptions.RequestException:

        st.error("Unable to load dashboard.")

    # =====================================================
    # KPI CARDS
    # =====================================================

    st.subheader("📊 Transaction Overview")

    c1, c2, c3 = st.columns(3)

    with c1:

        kpi_card(
            "Transactions",
            total_txn,
            "💳",
            "#2563eb"
        )

    with c2:

        kpi_card(
            "Frauds",
            fraud_txn,
            "🚨",
            "#dc2626"
        )

    with c3:

        kpi_card(
            "Safe",
            safe_txn,
            "✅",
            "#16a34a"
        )

    st.divider()

    # =====================================================
    # USER ANALYTICS
    # =====================================================

    left, right = st.columns([1,2])

    with left:

        st.subheader("📈 Fraud Summary")

        if total_txn == 0:

            st.info("No transaction history.")

        else:

            pie_df = pd.DataFrame(
                {
                    "Category":[
                        "Fraud",
                        "Safe"
                    ],
                    "Count":[
                        fraud_txn,
                        safe_txn
                    ]
                }
            )

            fig = px.pie(
                pie_df,
                values="Count",
                names="Category",
                hole=0.45,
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

        st.subheader("🤖 Model Performance")

        try:

            metrics_response = requests.get(
                f"{API_URL}/model-metrics",
                timeout=10
            )

            metrics_response.raise_for_status()

            metrics = metrics_response.json()

            m1,m2,m3,m4 = st.columns(4)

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

        except:

            st.warning(
                "Unable to load model metrics."
            )

    st.divider()
    
    # =====================================================
    # TRANSACTION ANALYSIS
    # =====================================================

    st.subheader("💳 Analyze New Transaction")

    with st.form("prediction_form"):

        # -------------------------------------------------
        # Transaction Information
        # -------------------------------------------------

        with st.expander("💳 Transaction Details", expanded=True):

            col1, col2 = st.columns(2)

            with col1:

                transaction_amount = st.number_input(
                    "Transaction Amount (₹)",
                    min_value=0.0,
                    value=1000.0
                )

                transaction_type = st.selectbox(
                    "Transaction Type",
                    [
                        "Online",
                        "POS",
                        "ATM",
                        "Transfer"
                    ]
                )

                merchant_category = st.selectbox(
                    "Merchant Category",
                    [
                        "Electronics",
                        "Grocery",
                        "Travel",
                        "Entertainment",
                        "Food"
                    ]
                )

                card_type = st.selectbox(
                    "Card Type",
                    [
                        "Credit",
                        "Debit"
                    ]
                )

            with col2:

                transaction_date = st.date_input(
                    "Transaction Date",
                    value=datetime.now().date()
                )

                transaction_time = st.time_input(
                    "Transaction Time",
                    value=datetime.now().time()
                )

                location = st.text_input(
                    "Location",
                    value="Kolkata"
                )

                device_type = st.selectbox(
                    "Device Type",
                    [
                        "Mobile",
                        "Desktop",
                        "Tablet"
                    ]
                )

        # -------------------------------------------------
        # Account Information
        # -------------------------------------------------

        with st.expander("🏦 Account Details"):

            col1, col2 = st.columns(2)

            with col1:

                account_balance = st.number_input(
                    "Account Balance",
                    min_value=0.0,
                    value=10000.0
                )

                card_age = st.number_input(
                    "Card Age (Years)",
                    min_value=0.0,
                    value=2.0
                )

            with col2:

                daily_transaction_count = st.number_input(
                    "Daily Transactions",
                    min_value=0,
                    value=3
                )

                avg_transaction_7d = st.number_input(
                    "Average Amount (7 Days)",
                    min_value=0.0,
                    value=500.0
                )

        # -------------------------------------------------
        # Security Information
        # -------------------------------------------------

        with st.expander("🛡 Security Information"):

            col1, col2 = st.columns(2)

            with col1:

                ip_flag = st.selectbox(
                    "Suspicious IP",
                    [0,1]
                )

                previous_fraud = st.selectbox(
                    "Previous Fraud",
                    [0,1]
                )

                failed_txn_7d = st.number_input(
                    "Failed Transactions (7 Days)",
                    min_value=0,
                    value=0
                )

            with col2:

                authentication_method = st.selectbox(
                    "Authentication Method",
                    [
                        "OTP",
                        "PIN",
                        "Biometric"
                    ]
                )

                transaction_distance = st.number_input(
                    "Transaction Distance",
                    min_value=0.0,
                    value=10.0
                )

                risk_score = st.slider(
                    "Risk Score",
                    0,
                    100,
                    20
                )

        submit = st.form_submit_button(
            "🔍 Analyze Transaction",
            use_container_width=True
        )

    # =====================================================
    # PREDICTION
    # =====================================================

    if submit:

        payload = {

            "username": st.session_state.username,

            "Transaction_Amount": transaction_amount,
            "Transaction_Type": transaction_type,
            "Timestamp": datetime.combine(
                                            transaction_date,
                                            transaction_time
                                        ).isoformat(),
            "Account_Balance": account_balance,
            "Device_Type": device_type,
            "Location": location,
            "Merchant_Category": merchant_category,
            "IP_Address_Flag": ip_flag,
            "Previous_Fraudulent_Activity": previous_fraud,
            "Daily_Transaction_Count": daily_transaction_count,
            "Avg_Transaction_Amount_7d": avg_transaction_7d,
            "Failed_Transaction_Count_7d": failed_txn_7d,
            "Card_Type": card_type,
            "Card_Age": card_age,
            "Transaction_Distance": transaction_distance,
            "Authentication_Method": authentication_method,
            "Risk_Score": risk_score
        }

        try:

            with st.spinner("🧠 AI Model is analyzing the transaction..."):

                response = requests.post(
                    f"{API_URL}/predict",
                    json=payload,
                    timeout=30
                )

            response.raise_for_status()

            result = response.json()

            probability = result["fraud_probability"]
            prediction = result["prediction"]

            st.divider()

            st.subheader("📈 Prediction Result")

            # -----------------------------------------
            # Fraud Probability Gauge
            # -----------------------------------------

            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=probability*100,
                    number={"suffix":"%"},
                    title={"text":"Fraud Probability"},
                    gauge={
                        "axis":{"range":[0,100]},
                        "bar":{"color":"red"},
                        "steps":[
                            {"range":[0,40],"color":"green"},
                            {"range":[40,70],"color":"orange"},
                            {"range":[70,100],"color":"red"}
                        ]
                    }
                )
            )

            fig.update_layout(height=350)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            col1,col2=st.columns(2)

            with col1:

                st.metric(
                    "Fraud Probability",
                    f"{probability:.2%}"
                )

            with col2:

                if prediction==1:

                    st.error("🚨 Fraudulent Transaction")

                else:

                    st.success("✅ Legitimate Transaction")

            # -----------------------------------------
            # Risk Alert
            # -----------------------------------------

            if probability>=0.90:

                st.error("🚨 Critical Risk")

            elif probability>=0.75:

                st.warning("⚠ High Risk")

            elif probability>=0.50:

                st.warning("🟠 Medium Risk")

            else:

                st.success("🟢 Low Risk")

        except requests.exceptions.Timeout:

            st.error("Prediction timed out.")

        except requests.exceptions.ConnectionError:

            st.error("Cannot connect to FastAPI server.")

        except requests.exceptions.RequestException:

            st.error("Prediction failed.")

        except Exception:

            st.error("Unexpected error occurred.")
    # =====================================================
    # RECENT TRANSACTIONS
    # =====================================================

    st.divider()

    st.subheader("📜 Recent Transactions")

    try:

        with st.spinner("Loading transaction history..."):

            response = requests.get(
                f"{API_URL}/transactions/{st.session_state.username}",
                timeout=10
            )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout:

        st.error("Request timed out.")
        return

    except requests.exceptions.ConnectionError:

        st.error("Cannot connect to FastAPI server.")
        return

    except requests.exceptions.RequestException:

        st.error("Unable to load transaction history.")
        return

    if len(data) == 0:

        st.info("No transaction history available.")

        return

    df = pd.DataFrame(data)

    # =====================================================
    # FORMAT DATA
    # =====================================================

    if "fraud_probability" in df.columns:

        df["fraud_probability"] = (
            df["fraud_probability"] * 100
        ).round(2)

    df.rename(
        columns={
            "id":"Transaction ID",
            "transaction_amount":"Amount",
            "fraud_probability":"Fraud %",
            "prediction":"Prediction",
            "transaction_time":"Timestamp"
        },
        inplace=True
    )

    if "Timestamp" in df.columns:

        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

        df = df.sort_values(
            "Timestamp",
            ascending=False
        )

    # =====================================================
    # SEARCH & FILTER
    # =====================================================

    c1, c2 = st.columns(2)

    with c1:

        search_amount = st.text_input(
            "🔍 Search Amount"
        )

    with c2:

        fraud_only = st.checkbox(
            "Show Fraud Only"
        )

    if search_amount:

        df = df[
            df["Amount"]
            .astype(str)
            .str.contains(
                search_amount,
                case=False,
                na=False
            )
        ]

    if fraud_only:

        df = df[
            df["Prediction"] == 1
        ]

    # =====================================================
    # TRANSACTION TREND
    # =====================================================

    st.subheader("📈 Transaction Trend")

    if not df.empty:

        trend_df = df.copy()

        trend_df["Date"] = trend_df["Timestamp"].dt.date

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
    # TRANSACTION TABLE
    # =====================================================

    st.subheader("📋 Transaction Records")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # SUMMARY
    # =====================================================

    st.divider()

    st.subheader("📊 Summary Statistics")

    left, right = st.columns(2)

    with left:

        st.metric(
            "Transactions",
            len(df)
        )

        if "Prediction" in df.columns:

            st.metric(
                "Frauds",
                (df["Prediction"] == 1).sum()
            )

            st.metric(
                "Safe",
                (df["Prediction"] == 0).sum()
            )

    with right:

        if "Amount" in df.columns:

            st.metric(
                "Average Amount",
                f"₹ {df['Amount'].mean():,.2f}"
            )

            st.metric(
                "Maximum Amount",
                f"₹ {df['Amount'].max():,.2f}"
            )

            st.metric(
                "Total Amount",
                f"₹ {df['Amount'].sum():,.2f}"
            )

    # =====================================================
    # DOWNLOAD REPORT
    # =====================================================

    st.divider()

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    filename = (
        f"transactions_"
        f"{datetime.now():%Y%m%d_%H%M%S}.csv"
    )

    st.download_button(
        "⬇ Download Transaction Report",
        csv,
        filename,
        "text/csv",
        use_container_width=True
    )

    # =====================================================
    # FOOTER
    # =====================================================

    st.divider()

    st.success(
        "✅ Dashboard Loaded Successfully"
    )

    st.caption(
        "Credit Card Fraud Detection System | "
        "Machine Learning + FastAPI + Streamlit"
    )