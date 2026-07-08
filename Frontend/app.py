import streamlit as st

from auth.login import login_page
from auth.register import register_page

from views.dashboard import dashboard_page
from views.transaction_history import transaction_history_page
from views.admin_dashboard import admin_dashboard_page

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Credit Card Fraud Detection",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# SESSION STATE
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

if "email" not in st.session_state:
    st.session_state.email = None

if "role" not in st.session_state:
    st.session_state.role = None

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>

    .main-title{
        font-size:40px;
        font-weight:bold;
        color:#1E88E5;
        text-align:center;
    }

    .subtitle{
        text-align:center;
        color:gray;
        margin-bottom:20px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# =====================================================
# NOT LOGGED IN
# =====================================================

if not st.session_state.logged_in:

    st.markdown(
        """
        <div class='main-title'>
            💳 Credit Card Fraud Detection System
        </div>

        <div class='subtitle'>
            AI Powered Banking Fraud Monitoring Platform
        </div>
        """,
        unsafe_allow_html=True
    )

    menu = st.sidebar.radio(
        "Navigation",
        ["Login", "Register"]
    )

    if menu == "Login":
        login_page()

    elif menu == "Register":
        register_page()

# =====================================================
# LOGGED IN
# =====================================================

else:

    st.sidebar.success(
        f"Logged in as {st.session_state.username}"
    )

    st.sidebar.info(
        f"Role: {st.session_state.role}"
    )

    # =================================================
    # USER MENU
    # =================================================

    if st.session_state.role == "user":

        page = st.sidebar.radio(
            "Navigation",
            [
                "Dashboard",
                "Transaction History"
            ]
        )

        if page == "Dashboard":
            dashboard_page()

        elif page == "Transaction History":
            transaction_history_page()

    # =================================================
    # ADMIN MENU
    # =================================================

    elif st.session_state.role == "admin":

        page = st.sidebar.radio(
            "Navigation",
            [
                "Dashboard",
                "Transaction History",
                "Admin Dashboard"
            ]
        )

        if page == "Dashboard":
            dashboard_page()

        elif page == "Transaction History":
            transaction_history_page()

        elif page == "Admin Dashboard":
            admin_dashboard_page()

    # =================================================
    # LOGOUT
    # =================================================

    st.sidebar.markdown("---")

    if st.sidebar.button("🚪 Logout"):

        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.email = None
        st.session_state.role = None

        st.rerun()