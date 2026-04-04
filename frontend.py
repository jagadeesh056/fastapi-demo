import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/predict"
st.title("Insurance Premium Category Predictor")

st.markdown("Enter your details below")

age = st.number_input("Age", min_value=1, max_value=60, value=30)
weight = st.number_input("Weight in kgs", min_value=1.0, value= 65.0)
height = st.number_input("Height in m", min_value=1.0, value=1.68)
income_lpa = st.number_input("Income", min_value=1.0, value=5.5)
smoker = st.selectbox("Are you a smoker?", options=[True, False])
city = st.text_input("City", value="Mumbai")
occupation = st.selectbox("Occupation", options=['retired', 'freelancer', 'student', 'government_job',
       'business_owner', 'unemployed', 'private_job'] )

if st.button("Predict Premium Category"):
    input_data = {
        "age": age,
        "weight": weight, 
        "height": height,
        "income_lpa": income_lpa, 
        "smoker": smoker,
        "city": city,
        "occupation": occupation 
    }

    try:
        response = requests.post(API_URL, json = input_data)
        if response.status_code == 200:
            result = response.json()
            category = result.get("predicted_category", "Not Found")
            st.success(f"Predicted Insurance Premium Category: **{category}**")

        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
    
    except requests.exceptions.ConnectionError:
        st.error("Could not connext to FASTAPI server, make sure running on 8000 port")
