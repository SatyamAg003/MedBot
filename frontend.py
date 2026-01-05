import streamlit as st
import requests
import base64
from PIL import Image

# Page config
st.set_page_config(page_title="MedBot", page_icon="🏥", layout="centered")

st.title("MedBot - AI-Powered Medical Assistant")
st.markdown("Upload an image and enter a prompt to receive AI-generated insights.")

# Function to call backend
def query_backend(prompt, encoded_image):
    api_url = "http://127.0.0.1:8000/generate"  # Change if hosted elsewhere
    payload = {"prompt": prompt, "image": encoded_image}
    response = requests.post(api_url, json=payload)
    if response.status_code == 200:
        return response.json().get("response", "No response from server")
    return f"Error: {response.status_code} - {response.text}"

# User input form
with st.form("input_form"):
    user_input = st.text_area("Enter your prompt:", height=150)
    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
    submit_button = st.form_submit_button("Generate Response")

# Process input
if submit_button:
    if user_input.strip() and uploaded_file:
        with st.spinner("Processing..."):
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)

            # Convert uploaded image to base64
            encoded_image = base64.b64encode(uploaded_file.getvalue()).decode("utf-8")

            # Call backend
            output = query_backend(user_input, encoded_image)
            st.success("Response Generated:")
            st.write(output)
    else:
        st.warning("Please enter a prompt and upload an image.")
