import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

query = """
query {
  transcripts(limit: 50) {
    id
    title
    date
  }
}
"""

response = requests.post(
    API_URL,
    headers=headers,
    json={"query": query}
)

if response.status_code == 200:
    data = response.json()
    for transcript in data["data"]["transcripts"]:
        print("Transcript Title:", transcript["title"])
        print("Transcript ID:", transcript["id"])
        print("Date:", transcript["date"])
        print("-" * 50)
else:
    print("Error:", response.status_code, response.text)
