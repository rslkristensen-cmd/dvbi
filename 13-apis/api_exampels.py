import sys

import requests

print(sys.executable)
print(requests.__version__)


# does not build a call, see no response = request.
req = requests.Request("GET", "http://165.22.92.178:8080")
prepared = requests.Session().prepare_request(req)

print(prepared.method, prepared.url)
for name, value in prepared.headers.items():
    print(f"{name}: {value}")


# get request always no body - since it is a get the response is .text
url = "http://165.22.92.178:8080/fib"
params = {"n": 7}
headers = {"authorization": "DM_DV_123#!"}

response = requests.get(url, params=params, headers=headers)

print(response.headers["Content-Type"])
print(response.request.url)
print(response.text)



import os
from dotenv import load_dotenv

load_dotenv(override=True)
rapidapi_key = os.environ["RAPIDAPI_KEY"]

url = "https://planets-by-api-ninjas.p.rapidapi.com/v1/planets"
params = {"name": "Mars"}
headers = {
    "x-rapidapi-key": rapidapi_key,
    "x-rapidapi-host": "planets-by-api-ninjas.p.rapidapi.com",
}

response = requests.get(url, params=params, headers=headers)
print(response.json())
# this coe above does the same as the beneith
planets = response.json()
print(planets)


url = "http://165.22.92.178:8080/responses"
params = {"format": "string"} # jeg har prøvet at ændre format til json, xml eller html
headers = {"authorization": "DM_DV_123#!"}

response = requests.get(url, params=params, headers=headers)

print(response.status_code, response.reason)
print(response.headers["Content-Type"])
print(response.text)


# Excercise 4 

# JSON

url = "http://165.22.92.178:8080/responses"
params = {"format": "json"}
headers = {"authorization": "DM_DV_123#!"}

response = requests.get(url, params=params, headers=headers)

print(response.headers["Content-Type"])
print(response.text)

# HTML

url = "http://165.22.92.178:8080/responses"
params = {"format": "html"}
headers = {"authorization": "DM_DV_123#!"}

response = requests.get(url, params=params, headers=headers)

print(response.headers["Content-Type"])
print(response.text)

# OUTPUT
# application/xml
# <?xml version="1.0" encoding="UTF-8"?><response>This is an XML response</response>

# XML

url = "http://165.22.92.178:8080/responses"
params = {"format": "xml"}
headers = {"authorization": "DM_DV_123#!"}

response = requests.get(url, params=params, headers=headers)

print(response.headers["Content-Type"])
print(response.text)

# OUTPUT
# application/xml
# <?xml version="1.0" encoding="UTF-8"?><response>This is an XML response</response>


# FROM SLIDE 22 lecture
url = "http://165.22.92.178:8080"
payload = {"x": [1, 2, 3], "y": ["a", "b", "c"]}
print(payload)

req = requests.Request("POST", url, json=payload)
# THE IDEA IS TO SEE THAT json=payload turns the dict into JSON
prepared = requests.Session().prepare_request(req)

print(prepared.method, prepared.url)
for name, value in prepared.headers.items():
    print(f"{name}: {value}")
print(prepared.body)


# FROM SLIDE 23 lecture
import numpy as np
import pandas as pd

# Simulate data
rng = np.random.default_rng(seed=1)
n = 100
x1 = rng.normal(size=n)
x2 = rng.normal(size=n)
x3 = rng.normal(size=n)
y = 2 * x1 + 3 * x2 + 2 * x3 + rng.normal(size=n)
df = pd.DataFrame({"y": y, "x1": x1, "x2": x2, "x3": x3}).round()

# Send the data to the API
url = "http://165.22.92.178:8080/lm"
headers = {"authorization": "DM_DV_123#!"}
payload = df.to_dict(orient="list")
response = requests.post(url, json=payload, headers=headers)
print(response.json())


# Exercise 5 
# FROM SLIDE 27 lecture
import numpy as np
import pandas as pd

# Simulate data
rng = np.random.default_rng(seed=1)
n = 70
x1 = rng.normal(size=n)
x2 = rng.normal(size=n)
y = 2 * x1 + 3 * x2 + 2 + rng.normal(size=n)
df = pd.DataFrame({"y": y, "x1": x1, "x2": x2}).round()

# Send the data to the API
url = "http://165.22.92.178:8080/lm"
headers = {"authorization": "DM_DV_123#!"}
payload = df.to_dict(orient="list")
response = requests.post(url, json=payload, headers=headers)
print(response.json())



# Google translate post API
url = "https://google-translate113.p.rapidapi.com/api/v1/translator/text"
payload = {"from": "en", "to": "da", "text": "Hello, world!"}
headers = {
    "x-rapidapi-key": rapidapi_key,
    "x-rapidapi-host": "google-translate113.p.rapidapi.com",
}

response = requests.post(url, json=payload, headers=headers)
result = response.json()
print(result["trans"])




# MOCK EXAM API CALL

url = "http://165.22.92.178:8080/names"
params = {"name_seed": 2026}
payload = {"which_name": ["Ada", "Grace", "Alan"]}
headers = {"authorization": "123#!2_DM_DV"}

response = requests.post(url, params=params, json=payload, headers=headers)

print(response.json())