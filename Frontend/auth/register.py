import re
import requests
import streamlit as st

from Frontend.config import API_URL

# =====================================================
# EMAIL VALIDATION
# =====================================================

def is_valid_email(email):

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.match(pattern, email))


# =====================================================
# REGISTER PAGE
# =====================================================

def register_page():

    st.subheader("📝 Create New Account")

    with st.form("register_form"):

        username = st.text_input("Username")

        email = st.text_input("Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submit = st.form_submit_button("Register")

    if submit:

        # ---------------------------------------
        # Clean Input
        # ---------------------------------------

        username = username.strip()
        email = email.strip().lower()

        # ---------------------------------------
        # Validation
        # ---------------------------------------

        if not username:

            st.warning("Username is required.")
            return

        if len(username) < 3:

            st.warning(
                "Username must contain at least 3 characters."
            )
            return

        if len(username) > 30:

            st.warning(
                "Username cannot exceed 30 characters."
            )
            return

        if not re.fullmatch(r"^[A-Za-z0-9_ ]{3,30}$", username):

            st.warning("Username can contain only letters, numbers, spaces and underscores.")
            return

        if not is_valid_email(email):

            st.warning(
                "Please enter a valid email address."
            )
            return

        if len(password) < 8:
            st.warning("Password must be at least 8 characters.")
            return
        
        if password != confirm_password:

            st.error(
                "Passwords do not match."
            )
            return

        payload = {
            "username": username,
            "email": email,
            "password": password
        }

        try:

            with st.spinner("Creating your account..."):

                response = requests.post(
                    f"{API_URL}/register",
                    json=payload,
                    timeout=10
                )

            # ---------------------------------------
            # SUCCESS
            # ---------------------------------------

            if response.ok:

                try:
                    result = response.json()

                except ValueError:

                    st.error(
                        "Invalid response received from server."
                    )

                    return

                st.success(
                    result.get(
                        "message",
                        "Registration successful."
                    )
                )

                st.success("Registration successful! You can now log in.")

            # ---------------------------------------
            # ERROR
            # ---------------------------------------

            else:

                try:

                    error = response.json()

                    st.error(
                        error.get(
                            "detail",
                            "Registration failed."
                        )
                    )

                except ValueError:

                    st.error(
                        "Unexpected response received from server."
                    )

        # ---------------------------------------
        # TIMEOUT
        # ---------------------------------------

        except requests.exceptions.Timeout:

            st.error(
                "Server is taking too long to respond. Please try again."
            )

        # ---------------------------------------
        # CONNECTION ERROR
        # ---------------------------------------

        except requests.exceptions.ConnectionError:

            st.error(
                "Cannot connect to the server. Please try again later."
            )

        # ---------------------------------------
        # NETWORK ERROR
        # ---------------------------------------

        except requests.exceptions.RequestException:

            st.error(
                "A network error occurred. Please try again."
            )

        # ---------------------------------------
        # UNEXPECTED ERROR
        # ---------------------------------------

        except Exception:

            st.error(
                "An unexpected error occurred. Please try again later."
            )