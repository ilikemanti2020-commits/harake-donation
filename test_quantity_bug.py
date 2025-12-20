import urllib.request
import urllib.parse
from http.cookiejar import CookieJar

# Setup cookie handling
cj = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
base_url = "http://127.0.0.1:5001"

# Login
login_data = urllib.parse.urlencode({
    'email': 'smk@gmail.com',
    'password': 'password123'
}).encode()
opener.open(f"{base_url}/login", data=login_data)

# Donate
donate_data = urllib.parse.urlencode({
    'flower': 'Lotus',
    'quantity': '5',
    'date': '2025-01-01',
    'frequency': 'One Time'
}).encode()
response = opener.open(f"{base_url}/donate", data=donate_data)
content = response.read().decode()

if "(x5)" in content:
    print("SUCCESS: Found (x5) in response.")
elif "(x1)" in content:
    print("FAILURE: Found (x1) in response despite sending quantity 5.")
else:
    print("UNKNOWN: Could not find quantity string in response.")
    print(content[:1000]) # Debug
