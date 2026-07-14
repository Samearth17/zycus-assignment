import streamlit as st

from app.services.account_brief_service import AccountBriefService
from app.services.triage_service import TriageService


st.set_page_config(page_title="SupportIQ", page_icon="🛠️")

service = TriageService()
account_service = AccountBriefService()

st.title("SupportIQ")

menu = st.sidebar.radio("View", ["Ticket Triage", "TAM Account Brief"])

if menu == "Ticket Triage":
    st.header("Ticket Triage")
    subject = st.text_input("Subject")
    body = st.text_area("Body")
    if st.button("Triage"):
        if subject and body:
            result = service.triage(subject, body)
            st.json(result)
        else:
            st.warning("Please enter both a subject and body.")
else:
    st.header("TAM Account Brief")
    account_id = st.text_input("Account ID")
    if st.button("Generate Brief"):
        if account_id:
            brief = account_service.build_account_brief(account_id)
            st.json(brief)
        else:
            st.warning("Please enter an account ID.")
