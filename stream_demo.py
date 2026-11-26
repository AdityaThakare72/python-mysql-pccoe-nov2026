import streamlit as st

st.title("This is the Demo")
st.markdown("ok")
st.write("this is write")

inp = st.number_input("enter")
st.button("click me")

# python -m streamlit run stream_demo.py