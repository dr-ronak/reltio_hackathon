import json
import requests
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

username = os.getenv('USERNAME')
password= os.getenv('PASSWORD')

headersAuth = {
    'Authorization': 'Basic cmVsdGlvX3VpOm1ha2l0YQ=='# + os.getenv('TOKEN'),
}

## Authentication request
def push_to_reltio(source):
    credential = {
    'grant_type': 'password',
    'username': 'Ronakkumar.Panchal',
    'password': 'Mahadev@257016'
    }
    response = requests.post('https://auth.reltio.com/oauth/token', headers=headersAuth, data=credential, verify=True)
    j = response.json()
    print(j['access_token'])

    url = 'https://test-usg.reltio.com/reltio/api/DeTJnkedT69bC2v/entities?options=partialOverride'
    headers = {'Authorization': 'Bearer  ' + j['access_token'],'Content-type': 'application/json'}
    response = requests.post(url, data=json.dumps(source), headers=headers)
    print(response.status_code)
    print(response.content)
