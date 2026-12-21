
import streamlit as st

st.set_page_config(
    page_title="CineSense",
    page_icon=None,
    layout="wide"
)

st.title("CineSense")
st.subheader("Movie Review Sentiment Classification")

st.write(
    "CineSense is a movie review sentiment classification "
    "project using LSTM and BERT."
)

st.info(
    "The application interface will be developed "
    "after model training and evaluation."
)
