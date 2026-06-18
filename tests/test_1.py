import requests

response = requests.post(
    "http://127.0.0.1:8000/query",
    json={"question": "What is the best crop for Gujarat?"}
)
print(response.json())