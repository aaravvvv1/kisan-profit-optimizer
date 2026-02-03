import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_fetcher import fetch_mandi_prices, get_mandi_distance

def calculate_profit(commodity, farm_coords, quantity_kg, mileage, fuel_price):
    
    # 1. Fetch Prices
    df = fetch_mandi_prices(commodity)
    if df is None or df.empty: return None

    # 2. Clean Data
    df['modal_price'] = pd.to_numeric(df['modal_price'], errors='coerce')
    df = df.dropna(subset=['modal_price'])
    if df.empty: return None
    
    # 3. Smart Filter (Optimization)
    # Sort by price descending and take top 15 candidates to save API calls
    df = df.sort_values('modal_price', ascending=False).head(15)
    
    distances = []
    valid_indices = []

    for index, row in df.iterrows():
        market_name = row.get('market', '')
        district_name = row.get('district', '')
        state_name = row.get('state', '')
        
        # Construct a searchable string: "Market, District"
        target = f"{market_name}, {district_name}"
        
        dist = get_mandi_distance(farm_coords, target)
        
        if dist is not None:
            distances.append(dist)
            valid_indices.append(index)
        else:
            # Retry with State if specific fail
            dist_retry = get_mandi_distance(farm_coords, f"{state_name}, India")
            if dist_retry:
                distances.append(dist_retry)
                valid_indices.append(index)

    # Filter dataframe to only keep rows where we found a distance
    df_final = df.loc[valid_indices].copy()
    df_final['distance_km'] = distances

    if df_final.empty: return None

    # 4. Profit Formula
    df_final['transport_cost'] = ((df_final['distance_km'] * 2) / mileage) * fuel_price
    df_final['gross_revenue'] = (df_final['modal_price'] / 100) * quantity_kg
    df_final['net_profit'] = df_final['gross_revenue'] - df_final['transport_cost']
    df_final['fuel_cost'] = df_final['transport_cost']
    
    # 5. Sort and SELECT ONLY 6 COLUMNS (This prevents the crash)
    df_sorted = df_final.sort_values(by='net_profit', ascending=False)
    
    return df_sorted[['market', 'state', 'modal_price', 'distance_km', 'fuel_cost', 'net_profit']]