import requests
import ssl
import pandas as pd
import json
import re
from urllib3.poolmanager import PoolManager
from requests.adapters import HTTPAdapter
import os
from dotenv import load_dotenv

load_dotenv()

Trans_id=os.getenv('TRANS_ID')
CRM_TOKEN=os.getenv('CRM_TOKEN')
FIREBASE_API_KEY=os.getenv('FIREBASE_API_KEY')
FIREBASE_URL=os.getenv('FIREBASE_URL')
CRM_URL=os.getenv('CRM_URL')



class SSLAdapter(HTTPAdapter):
    def init_poolmanager(self, connections, maxsize, block=False):
        ctx = ssl.create_default_context()

        # Load multiple certs individually
        ctx.load_verify_locations(cafile=r"C:\Users\devar\Documents\Code\fireflies\greenestep-root.pem")
        ctx.load_verify_locations(cafile=r"C:\Users\devar\Documents\Code\fireflies\greenestep-ca.pem")
        ctx.load_verify_locations(cafile=r"C:\Users\devar\Documents\Code\fireflies\greenestep-secure.pem")

        self.poolmanager = PoolManager(
            num_pools=connections,
            maxsize=maxsize,
            block=block,
            ssl_context=ctx
        )

session = requests.Session()
session.mount("https://", SSLAdapter())


url = FIREBASE_URL

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {FIREBASE_API_KEY}"
}

query = """
query Transcript($transcriptId: String!) {
  transcript(id: $transcriptId) {
    id
    dateString
    speakers {
      id
      name
    }
    title
    host_email
    organizer_email
    calendar_id
    user {
      user_id
      email
      name
      recent_meeting
      minutes_consumed
    }
    meeting_attendees {
      displayName
      email
      phoneNumber
      name
      location
    }
    meeting_attendance {
      name
      join_time
      leave_time
    }
    summary {
      keywords
      action_items
    }
  }
}
"""

variables = {
    "transcriptId": Trans_id
}

response = requests.post(
    url,
    headers=headers,
    json={"query": query, "variables": variables}
)


data = response.json()
# print(json.dumps(data, indent=2))
transcript = data.get("data", {}).get("transcript", {})


transcript_id = transcript.get("id")
title = transcript.get("title")
meeting_date = transcript.get("dateString") or transcript.get("date")
meeting_date=pd.to_datetime(meeting_date).strftime("%m-%d-%Y") if meeting_date else "N/A"
action_items= transcript.get("summary", {}).get("action_items", "")
meeting_attendees = transcript.get("meeting_attendance", {})
count = 0
df=[]

for attendance in meeting_attendees:
    name = attendance.get("name")
    join_time = attendance.get("join_time")
    leave_time = attendance.get("leave_time")
    
    join_time = pd.to_datetime(join_time).strftime("%H:%M:%S") if join_time else "N/A"
    leave_time = pd.to_datetime(leave_time).strftime("%H:%M:%S") if leave_time else "N/A"
    
    Time_spent = (
        round((pd.to_datetime(leave_time) - pd.to_datetime(join_time)).total_seconds() / 60)
        if join_time != "N/A" and leave_time != "N/A" else "N/A"
    )
    
    df.append({
        "Employee_Name": name,
        "Date_Connected": meeting_date,
        "Time_spend(min)": Time_spent
    })

    print(f"Name: {name}, \n Join Time: {join_time}, \n Leave Time: {leave_time} \n")
    count += 1

lines = action_items.strip().split('\n')

items = []
person = None

for line in lines:
    if "**" in line:
        person = line.strip("*").strip()
    else:
        match = re.match(r"(.+?)\s*\((\d{2}:\d{2})\)", line)
        if match and person:
            items.append({
                "person": person,
                "task": match.group(1).strip(),
                "time": match.group(2)
            })

for item in items:
  name=item['person']
  task=item['task']

  url = CRM_URL

  payload = json.dumps({
    "request": {
      "data": {
        "action_type": "C",
        "general": {
          "entity_type": "3",
          "entity_code": "ASWATHI",
          "summary": task,
          "details": task,
          "assigned_user": "ASWATHI",
          "assigned_user_addl": "",
          "escalated_user": "DHANESH",
          "escalated_user_addl": None,
          "is_remind": "F",
          "date_remind": None,
          "date_start": "2025-07-29T01:00:00Z",
          "date_end": "2025-07-31T01:30:00Z",
          "task_status": 1,
          "priority": 1,
          "progress_per": 1,
          "region": None,
          "org_unit": "1",
          "fn_group": 23,
          "fn_name": 1,
          "req_type": "1",
          "proc_name": None,
          "proc_stage": None,
          "proc_status": None,
          "parent_task_id": None,
          "is_entity_visible": "T",
          "is_partner_visible": "F",
          "project_code": None,
          "ship_code": None,
          "tran_type": "",
          "tran_no": "",
          "product_code": None
        },
        "ext_data": {
          "extstr1": "",
          "extnum1": "",
          "extdate1": "",
          "extlog1": "",
          "extnote1": ""
        }
      }
    }
  })

  headers = {
    'Authorization': f'Bearer {CRM_TOKEN}',
    'Content-Type': 'application/json'
  }

  response = session.post(url, data=payload, headers=headers)

  print(response.text)
  
  

df = pd.DataFrame(df)
df=df[df['Employee_Name']!="Aswathi's Notetaker"]
df.to_csv("Weekly_connect.csv", index=False)

print(f"\n🗓️ Meeting date: {meeting_date}")
print(f"📝 Action Items: {action_items}")
print(f"✅ Total Meeting Attendees: {count}")