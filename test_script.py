import requests
import json

# The URL of your local Flask app's predict endpoint
url = "http://127.0.0.1:8080/predict"

# Read the C-CDA XML data from your file
try:
    with open("sample-ccda.xml", "r", encoding="utf-8") as f:
        xml_data = f.read()
except FileNotFoundError:
    print("Error: sample-ccda.xml not found. Please create the file.")
    exit()

# Optional: Define headers, including the model ID
headers = {
    "Content-Type": "text/plain",
    "X-Model-Id": "gemini-1.5-flash"
}

print("--- Sending request to Flask app... ---")

# Make the POST request
try:
    response = requests.post(url, data=xml_data.encode('utf-8'), headers=headers)

    # Print the results
    print(f"Status Code: {response.status_code}")
    
    # Pretty-print the JSON response
    print("--- Response JSON ---")
    print(json.dumps(response.json(), indent=2))

except requests.exceptions.ConnectionError as e:
    print(f"Connection Error: Could not connect to {url}. Is the Flask app running?")