import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime, timedelta

# =============================
# CONFIG (CHANGE ONLY API KEY)
# =============================
API_KEY ="579b464db66ec23bdd000001a02e0a29c30a40395d94c85368c4c716"
RESOURCE_ID = "35985678-0d79-46b4-9ed6-6f13308a1d24"

BASE_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

# =============================
# SESSION WITH RETRIES
# =============================
session = requests.Session()

retry_strategy = Retry(
    total=5,
    backoff_factor=2,
    status_forcelist=[500, 502, 503, 504],
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)

# =============================
# DATE LOGIC (TODAY → YESTERDAY)
# =============================
dates_to_try = [
    datetime.now(),
    datetime.now() - timedelta(days=1),
    datetime.now() - timedelta(days=2),
]

def fetch_data(arrival_date):
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": 10,
        "filters[Arrival_Date]": arrival_date
    }
    return session.get(BASE_URL, params=params, timeout=45)

# =============================
# MAIN LOGIC
# =============================
print("🔍 Checking Agmarknet API...\n")

for dt in dates_to_try:
    date_str = dt.strftime("%d-%m-%Y")
    print(f"Trying date: {date_str}")

    try:
        response = fetch_data(date_str)

        if response.status_code == 200:
            data = response.json()

            if data.get("records"):
                print("✅ DATA FOUND\n")
                for r in data["records"]:
                    print(
                        f"{r['State']} | {r['Market']} | {r['Commodity']} | "
                        f"Modal Price: ₹{r['Modal_Price']} | Date: {r['Arrival_Date']}"
                    )
                break
            else:
                print("⚠️ No data for this date\n")

        else:
            print("❌ HTTP Error:", response.status_code)

    except Exception as e:
        print("❌ Error:", e)

else:
    print("❌ No data found in last 3 days")

print("\n🚀 Script finished")
