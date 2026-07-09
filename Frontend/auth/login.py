import streamlit as st
import requests

from Frontend.config import API_URL


# =====================================================
# LOGIN PAGE
# =====================================================

def login_page():

    st.subheader("🔐 Login")

    with st.form("login_form"):

        username = st.text_input(
            "Username"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        submit = st.form_submit_button(
            "Login"
        )

    if submit:

        # -----------------------------
        # Validate Input
        # -----------------------------

        if not username.strip() or not password.strip():

            st.warning(
                "Please fill all fields."
            )

            return

        payload = {
            "username": username.strip(),
            "password": password
        }

        try:

            with st.spinner("Logging in..."):

                response = requests.post(
                    f"{API_URL}/login",
                    json=payload,
                    timeout=10
                )

            # -----------------------------
            # SUCCESS
            # -----------------------------

            if response.status_code == 200:

                try:

                    data = response.json()

                except ValueError:

                    st.error(
                        "Invalid response received from server."
                    )

                    return

                user = data.get("user")

                if not user:

                    st.error(
                        "User information is missing in the server response."
                    )

                    return

                # Clear any previous session data
                st.session_state.clear()

                st.session_state.logged_in = True
                st.session_state.username = user.get("username")
                st.session_state.email = user.get("email")
                st.session_state.role = user.get("role")

                st.success(
                    "Login Successful!"
                )

                st.rerun()

            # -----------------------------
            # LOGIN FAILED
            # -----------------------------

            else:

                try:

                    error = response.json()

                    st.error(
                        error.get(
                            "detail",
                            "Login failed."
                        )
                    )

                except ValueError:

                    st.error(
                        "Unexpected response received from server."
                    )

        # -----------------------------
        # Timeout
        # -----------------------------

        except requests.exceptions.Timeout:

            st.error(
                "Server is taking too long to respond. Please try again."
            )

        # -----------------------------
        # Connection Error
        # -----------------------------

        except requests.exceptions.ConnectionError:

            st.error(
                "Cannot connect to the FastAPI server. Please ensure it is running."
            )

        # -----------------------------
        # Request Error
        # -----------------------------

        except requests.exceptions.RequestException:

            st.error(
                "A network error occurred. Please try again."
            )

        # -----------------------------
        # Unexpected Error
        # -----------------------------

        except Exception:

            st.error(
                "An unexpected error occurred. Please try again later."
            )