# 🌾 Kisan Profit Optimizer

> **Empowering Indian Farmers with Data-Driven Decisions**

A real-time agricultural intelligence tool that helps farmers find the most profitable APMC market for their harvest. It calculates the **Net Realizable Value** by analyzing live market prices and deducting precise transportation costs based on distance and fuel prices.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)
![API](https://img.shields.io/badge/API-Govt_of_India-orange)

## 💡 The Problem
Farmers often sell their produce at the nearest market (Mandi) because they lack information about prices in neighboring districts. However, a market 50km away might offer a price high enough to cover the extra transport cost and still yield a significantly higher profit.

## 🚀 Key Features
* **Live Market Data:** Fetches real-time commodity prices from the Government of India's Agmarknet API.
* **Precise Routing:** Uses TomTom API to calculate exact road distances (not just straight lines) between the farm and specific markets.
* **Profit Engine:** Calculates "Net Profit" by subtracting fuel costs (customizable mileage & fuel price) from Gross Revenue.
* **Interactive Analytics:** Visualizes price trends, distance-vs-profit trade-offs, and state-wise opportunities using Plotly charts.
* **Smart Fallback:** Automatically expands search radius from specific markets to district-level data if local market coordinates are missing.

## 🛠️ Tech Stack
* **Frontend:** Streamlit (Python)
* **Data Processing:** Pandas
* **Visualization:** Plotly & Plotly Express
* **APIs:**
    * *Agmarknet (Open Govt Data Platform)* - For Commodity Prices
    * *TomTom Routing API* - For Geocoding & Distance Matrix
    * *Nominatim (Geopy)* - For Location Search

## ⚙️ Installation & Setup

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/aaravvvv1/kisan-profit-optimizer.git](https://github.com/aaravvvv1/kisan-profit-optimizer.git)
    cd kisan-profit-optimizer
    ```

2.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up API Keys**
    Create a `.env` file in the root directory and add your keys:
    ```env
    AGMARKNET_API_KEY="your_api_key_here"
    TOMTOM_API_KEY="your_tomtom_key_here"
    ```

4.  **Run the App**
    ```bash
    streamlit run app.py
    ```

## 📊 How It Works
1.  **Input:** User enters location (e.g., "Nashik"), crop (e.g., "Onion"), and vehicle details.
2.  **Fetch:** The app queries the Govt API for all markets selling that crop today.
3.  **Filter:** It selects the top 15 highest-paying markets.
4.  **Route:** It calculates the exact driving distance to each of those 15 markets.
5.  **Compute:** It applies the formula:
    $$ \text{Net Profit} = (\text{Price} \times \text{Qty}) - \left( \frac{\text{Distance} \times 2}{\text{Mileage}} \times \text{Fuel Price} \right) $$
6.  **Rank:** Displays the markets ranked by highest actual profit.

---
*Developed with ❤️ for Indian Agriculture.*
