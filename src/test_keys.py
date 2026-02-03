import os
import requests
from dotenv import load_dotenv
import urllib3

# Ignore SSL warnings for Govt API
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 1. Load Environment Variables
load_dotenv()
AGMARKNET_API_KEY = os.getenv("AGMARKNET_API_KEY")
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")
FUEL_API_KEY = os.getenv("FUEL_API_KEY")
FUEL_API_HOST = os.getenv("FUEL_API_HOST")

print("\n--- 🔍 DIAGNOSTIC TEST (v2.1 FIXED) ---")

# TEST 1: Check Keys Existence
print(f"1. Checking .env file...")
if not AGMARKNET_API_KEY: print("   ❌ Agmarknet Key: MISSING in .env")
else: print(f"   ✅ Agmarknet Key: Found (starts with {AGMARKNET_API_KEY[:4]}...)")

if not TOMTOM_API_KEY: print("   ❌ TomTom Key: MISSING in .env")
else: print(f"   ✅ TomTom Key: Found (starts with {TOMTOM_API_KEY[:4]}...)")

if not FUEL_API_KEY: print("   ❌ Fuel Key: MISSING in .env")
else: print(f"   ✅ Fuel Key: Found")

print("\n--- 📡 CONNECTIVITY TEST ---")

# TEST 2: TomTom (Routing)
print("2. Testing TomTom API (Nashik -> Mumbai)...")
try:
    # Route from Nashik to Mumbai
    url = f"https://api.tomtom.com/routing/1/calculateRoute/19.99,73.78:19.07,72.87/json?key={TOMTOM_API_KEY}"
    r = requests.get(url, timeout=5)
    
    if r.status_code == 200:
        dist = r.json()['routes'][0]['summary']['lengthInMeters'] / 1000
        print(f"   ✅ SUCCESS! Distance calculated: {dist:.2f} km")
    elif r.status_code == 403:
        print(f"   ❌ FAILED. Key Invalid (403). Check for spaces in .env!")
    else:
        print(f"   ❌ FAILED. Error: {r.status_code} - {r.text}")
except Exception as e:
    print(f"   ❌ CRASHED: {e}")

# TEST 3: Govt API (Markets)
print("\n3. Testing Govt Mandi API (Using Updated Resource ID)...")
RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070" 

url = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
params = {"api-key": AGMARKNET_API_KEY, "format": "json", "limit": 1}

try:
    r = requests.get(url, params=params, verify=False, timeout=5)
    if r.status_code == 200 and 'records' in r.json():
        print(f"   ✅ SUCCESS! Found data for: {r.json()['records'][0]['market']}")
    else:
        print(f"   ❌ FAILED. Status: {r.status_code}")
        if r.status_code == 401:
            print("      -> API Key Invalid or Expired.")
        elif "resource_id" in r.text:
            print("      -> Resource ID might be wrong/expired.")
        else:
            print(f"      -> Response: {r.text[:100]}")
except Exception as e:
    print(f"   ❌ CRASHED: {e}")

# TEST 4: Fuel API
print("\n4. Testing Fuel API...")
if FUEL_API_KEY:
    try:
        url = f"https://{FUEL_API_HOST}/v1/fuel-prices"
        headers = {"x-rapidapi-key": FUEL_API_KEY, "x-rapidapi-host": FUEL_API_HOST}
        qs = {"state": "Maharashtra"}
        r = requests.get(url, headers=headers, params=qs, timeout=5)
        
        if r.status_code == 200:
            print(f"   ✅ SUCCESS! Data received.")
        else:
            print(f"   ❌ FAILED. Status: {r.status_code}. Msg: {r.text[:50]}")
    except Exception as e:
        print(f"   ❌ CRASHED: {e}")
else:
    print("   ⚠️ SKIPPED (No Fuel Key found)")

print("\n--------------------------")