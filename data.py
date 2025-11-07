import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=r"C:\Users\devar\Documents\Code\GIFT\.env")

cookie_ticket= os.getenv('IBT_COOKIE')
URL=os.getenv('UPLOAD_URL')
    
#Upload to GIFT

import requests

url = URL

payload = {'collection_id': '303',
'type': 'Replace',
'fieldMapped': 'Object'}

files=[
  ('csvFile',('Weekly_connect.csv',open(r'C:\Users\devar\Documents\Code\fireflies\Weekly_connect.csv','rb'),'text/csv'))
]

headers = {
  'Cookie': f'ticket={cookie_ticket}',
}

response = requests.request("POST", url, headers=headers, data=payload, files=files)

print(response.text)