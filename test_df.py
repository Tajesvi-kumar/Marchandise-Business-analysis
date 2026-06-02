import streamlit as st
import pandas as pd

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})

key = "my_df"
state = st.session_state.get(key)
st.write("State Type:", type(state))
st.write("State Before:", state)

event = st.dataframe(st.session_state.df, key=key, on_select="rerun", selection_mode="single-row")

st.write("Event rows:", event.selection.rows)
