import os
import requests
import pandas as pd
import re
import random
from geopy.geocoders import Nominatim
from dotenv import load_dotenv
import urllib3
import time

# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()
AGMARKNET_API_KEY = os.getenv("AGMARKNET_API_KEY")
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")

# WORKING RESOURCE ID (Verified Feb 2026)
RESOURCE_ID = "35985678-0d79-46b4-9ed6-6f13308a1d24"

# --- 1. DYNAMIC CROP LIST ---
def get_commodity_list():
    try:
        url = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
        params = {"api-key": AGMARKNET_API_KEY, "format": "json", "limit": 2000}
        response = requests.get(url, params=params, verify=False, timeout=15)
        data = response.json()
        
        if 'records' in data:
            all_crops = [item['commodity'] for item in data['records']]
            unique_crops = sorted(list(set(all_crops)))
            if len(unique_crops) > 5: return unique_crops
            
    except Exception as e:
        print(f"⚠️ Crop List Fetch Failed: {e}")

    return sorted([
        "Ajwan", "Arecanut(Betelnut/Supari)", "Arhar (Tur/Red Gram)(Whole)", "Bajra(Pearl Millet/Cumbu)", 
        "Banana", "Barley (Jau)", "Beans", "Bengal Gram(Gram)(Whole)", "Bhindi(Ladies Finger)", 
        "Bitter Gourd", "Black Pepper", "Bottle Gourd", "Brinjal", "Cabbage", "Capsicum", "Carrot", 
        "Cauliflower", "Chikoos(Sapota)", "Chili Red", "Coconut", "Coffee", "Coriander(Leaves)", 
        "Cotton", "Cucumber(Kheera)", "Drumstick", "Garlic", "Ginger(Green)", "Grapes", "Green Chilli", 
        "Groundnut", "Guava", "Jaggery", "Lemon", "Maize", "Mango", "Methi(Leaves)", "Mustard", 
        "Onion", "Orange", "Paddy(Dhan)(Common)", "Papaya", "Pineapple", "Pomegranate", "Potato", 
        "Pumpkin", "Rice", "Soyabean", "Spinach", "Sugarcane", "Sunflower", "Sweet Potato", 
        "Tomato", "Turmeric", "Water Melon", "Wheat"
    ])

# --- 2. MANDI PRICES ---
def fetch_mandi_prices(commodity="Tomato", limit=100):
    url = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
    params = {
        "api-key": AGMARKNET_API_KEY, 
        "format": "json", 
        "filters[commodity]": commodity, 
        "limit": limit
    }
    try:
        response = requests.get(url, params=params, verify=False, timeout=10)
        data = response.json()
        if 'records' in data:
            df = pd.DataFrame(data['records'])
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            return df
    except: return None

# --- 3. SMART LOCATION (The Fix for Distance) ---
def get_location_details(query_string):
    """
    Robust geocoding that tries multiple variations to find a match.
    """
    geolocator = Nominatim(user_agent="kisan_profit_v4_fix")
    
    # 1. Try the exact query first (e.g. "Mumbai APMC, Mumbai")
    try:
        location = geolocator.geocode(query_string, addressdetails=True, timeout=3)
        if location: return {'coords': [location.longitude, location.latitude], 'address': location.address}
    except: pass
    
    # 2. CLEANING: Remove "APMC", "Mandi", brackets
    clean_name = re.sub(r'\s*\(.*?\)\s*', '', query_string) 
    clean_name = re.sub(r'\s*(APMC|Mandi|Market|Uzhavar Sandhai)\s*', '', clean_name, flags=re.IGNORECASE).strip()
    
    try:
        location = geolocator.geocode(clean_name + ", India", timeout=3)
        if location: return {'coords': [location.longitude, location.latitude], 'address': location.address}
    except: pass
    
    # 3. FALLBACK: Extract District/State if possible
    # We assume query comes in as "MarketName, District"
    if "," in query_string:
        district_part = query_string.split(",")[-1].strip() # Take the part after comma
        try:
            # Search for just the district
            location = geolocator.geocode(f"{district_part}, India", timeout=3)
            if location: return {'coords': [location.longitude, location.latitude], 'address': location.address}
        except: pass
        
    return None

# --- 4. DISTANCE ENGINE ---
def get_mandi_distance(farm_coords, target_string):
    """
    Calculates distance. target_string should be "MarketName, District".
    """
    # Get coordinates for the market (using the new smart function)
    mandi_data = get_location_details(target_string)
    
    if mandi_data:
        mandi_coords = mandi_data['coords']
        
        # Call TomTom
        origin = f"{farm_coords[1]},{farm_coords[0]}" 
        destination = f"{mandi_coords[1]},{mandi_coords[0]}"
        url = f"https://api.tomtom.com/routing/1/calculateRoute/{origin}:{destination}/json"
        params = {"key": TOMTOM_API_KEY, "routeRepresentation": "summaryOnly"}

        try:
            response = requests.get(url, params=params, timeout=4)
            data = response.json()
            if 'routes' in data:
                return round(data['routes'][0]['summary']['lengthInMeters'] / 1000, 2)
        except:
            pass
            
    # FINAL FAIL-SAFE: If absolutely nothing is found, return None 
    # (Processor will filter these out instead of showing random numbers)
    return None