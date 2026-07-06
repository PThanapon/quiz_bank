import streamlit as st
import requests

st.title("Auth Testing") 

if "session" not in st.session_state:
    st.session_state.session = requests.Session()

session = st.session_state.session

with st.form("Register"):
    user_reg = st.text_input("Enter your username")
    pass1_reg = st.text_input("Enter your password")
    pass2_reg = st.text_input("Confirm your password")
    register = st.form_submit_button("Register")

    if register:
        if pass1_reg != pass2_reg:
            st.warning("Passwords do not match. Please try again.")
        else:
            res = session.post(
                "http://localhost:8000/register",
                json={"username": user_reg, "password": pass2_reg}
            )
            data = res.json()

            if data["status"]:
                st.success("Register success")
            else:
                st.warning(data["message"])

with st.form("Login"):
    user_login = st.text_input("Enter your username")
    pass_login = st.text_input("Enter your password")
    login = st.form_submit_button("Login")

    if login:
        res = session.post(
            "http://localhost:8000/login",
            json={"username": user_login, "password": pass_login}
        )
        data = res.json()

        if data["status"]:
            st.success("Login success")
        else:
            st.warning(data["message"])

logout = st.button("Logout")
if logout:
    res = session.get(
        "http://localhost:8000/logout",
    )
    data = res.json()

    if data["status"]:
        st.success("Logout success")
    else:
        st.warning(data["message"])

with st.form("Delete"):
    user_delete = st.text_input("Enter your username")
    pass_delete = st.text_input("Enter your password")
    delete = st.form_submit_button("Delete Account")

    if delete:
        res = session.post(
            "http://localhost:8000/delete",
            json={"username": user_delete, "password": pass_delete}
        )
        data = res.json()

        if data["status"]:
            st.success("Successfully delete account")
        else:
            st.warning(data["message"])

        


