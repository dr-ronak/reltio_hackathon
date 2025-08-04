import streamlit as st
from PIL import Image
import pytesseract
import openai
import json
import requests
import os
import uuid
from api_task import push_to_reltio
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up OpenAI API key and Reltio API details from environment variables
openai.api_key = os.getenv('OPEN_API_KEY')
RELTIO_API_KEY = os.getenv('RELTIO_API_KEY')
RELTIO_TENANT_URL = os.getenv('RELTIO_TENANT_URL')
RELTIO_API_URL = f"{RELTIO_TENANT_URL}/entities"

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'

# Model configuration
MODEL_CONFIG = {
    "temperature": 0.2,
    "max_tokens": 2000
}

# Function to extract text from image using Tesseract OCR
def extract_text_from_image(image_path):
    image = Image.open(image_path)
    # Optional: Preprocess the image (e.g., convert to grayscale)
    extracted_text = pytesseract.image_to_string(image)
    return extracted_text

# Function to generate output in JSON format with Reltio structure
def generate_output(extracted_text, uploaded_file, document_id):
    input_prompt = f"""
    You are an expert in analyzing and extracting meaningful information from handwritten documents.
  
    {extracted_text}
      
      You need to get output like below Reltio_Json:
          [
            {{
            "crosswalks": [
                {{
                "value": "SD_{str(uuid.uuid4())}",
                "type": "configuration/sources/ScanDocuments"
                }}
            ],
            "attributes": {{
                "patient_id": [{{
                    "value": "P_{str(uuid.uuid4())}"
                }}],
                "patient_name": [{{
                    "value": "John Doe"
                }}],
                "address": [{{
                    "value": "123 Main St, Anytown, USA"
                }}],
                "sex": [{{
                    "value": "Male"
                }}],
                "age": [{{
                    "value": 45
                }}],
                "DoctorInfo": [{{
                    "value": {{
                        "doctor_id": [{{
                            "value": "D_{str(uuid.uuid4())}"
                        }}],
                        "doctor_name": [{{
                            "value": "Dr. Smith"
                        }}],
                        "address": [{{
                            "value": "456 Oak St, Anytown, USA"
                        }}],
                        "qualification": [{{
                            "value": "MD"
                        }}],
                        "speciality": [{{
                            "value": "Cardiology"
                        }}],
                        "phone": [{{
                            "value": "123-456-7890"
                        }}]
                    }},
                    "refEntity": {{
                        "type": "configuration/entityTypes/DoctorInfo",
                        "crosswalks": [{{
                            "type": "configuration/sources/ScanDocuments",
                            "value": "PD_{str(uuid.uuid4())}"
                        }}]
                    }},
                    "refRelation": {{
                        "type": "configuration/relationTypes/is_diagnosed_by"
                    }}
                }}]
            }},
            "type": "configuration/entityTypes/PatientInfo"
            }}
        ]
          
    """

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "system", "content": input_prompt}],
        max_tokens=MODEL_CONFIG["max_tokens"],
        temperature=MODEL_CONFIG["temperature"],
        n=1
    )

    cleaned_response_text = response['choices'][0]['message']['content'].strip()
    try:
        has_document_properties = json.loads(cleaned_response_text)
    except json.JSONDecodeError:
        has_document_properties = {"error": "Could not parse JSON", "raw_text": cleaned_response_text}
    
    return {
        "document": {
            "document_id": str(document_id),
            "document_title": uploaded_file.name,
            "has_document_properties": has_document_properties
        }
    }

# Function to extract JSON from raw_text
def extract_reltio_json_from_raw_text(data):
    raw_text = data["document"]["has_document_properties"]["raw_text"]
    try:
        # Find the JSON part in the raw_text
        start_index = raw_text.find("[")
        end_index = raw_text.rfind("]") + 1

        # Extract and parse the JSON substring
        json_string = raw_text[start_index:end_index]
        extracted_json = json.loads(json_string)
        return extracted_json
    except Exception as e:
        return {"error": "Failed to extract JSON", "details": str(e)}

# Custom title with reduced font size
st.sidebar.image("logos/doctor_management.png", width=200)

st.markdown(
    "<h1 style='font-size: 32px; color: green;'>Automated Data Extraction and Integration</h1>",
    unsafe_allow_html=True
)

uploaded_files = st.file_uploader("Choose image files", type=["jpg", "png"], accept_multiple_files=True)
output_file_path = "consolidated_output.json"

all_documents = []

if uploaded_files:
    for idx, uploaded_file in enumerate(uploaded_files, start=1):
        file_path = f"{uploaded_file.name}"
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.image(file_path, caption=uploaded_file.name, use_column_width=True)

        # Extract text from image using Tesseract OCR
        extracted_text = extract_text_from_image(file_path)
        st.write(f"Extracted Text: {extracted_text}")  # Debugging line to check the extracted text

        # Generate JSON output using OpenAI model
        output_json = generate_output(extracted_text, uploaded_file, idx)
        st.json(output_json)

        # Append to the list of all documents
        all_documents.append(output_json)

    # Save consolidated JSON to file
    with open(output_file_path, "w") as json_file:
        json.dump(all_documents, json_file, indent=4)

    st.success(f"Text extracted and saved to {output_file_path}")

    # Transform the consolidated JSON to Reltio format and extract JSON from raw_text section
    reltio_json = extract_reltio_json_from_raw_text(output_json)

    # Print Reltio JSON
    print(json.dumps(reltio_json, indent=4))

    # Save the transformed JSON to file
    reltio_output_file_path = "reltio_output_1.json"
    with open(reltio_output_file_path, "w") as json_file:
        json.dump(reltio_json, json_file, indent=4)

    st.success(f"Transformed JSON saved to {reltio_output_file_path}")

    push_to_reltio(reltio_json)
