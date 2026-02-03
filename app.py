import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data_fetcher import get_location_details, get_commodity_list
from src.processor import calculate_profit

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Kisan Profit Optimizer", 
    page_icon="🌾", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CACHING THE CROP LIST (Performance) ---
@st.cache_data(ttl=3600)
def load_crops():
    return get_commodity_list()

# --- AGRICULTURAL THEME CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] { 
        font-family: 'Poppins', sans-serif; 
    }
    
    /* Main Background - Agricultural Theme */
    .stApp { 
        background: linear-gradient(135deg, #1a3c14 0%, #2d5016 25%, #4a7c3b 75%, #6aa84f 100%);
        background-attachment: fixed;
    }
    
    /* Animated Background Pattern */
    .stApp::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        opacity: 0.05;
        background-image: 
            repeating-linear-gradient(45deg, transparent, transparent 35px, rgba(255,255,255,.1) 35px, rgba(255,255,255,.1) 70px);
        pointer-events: none;
        z-index: 0;
    }
    
    /* Header Styling */
    h1 {
        color: #fff;
        font-weight: 800;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.4);
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #ffeb3b 0%, #fdd835 50%, #f9a825 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    h2 {
        color: #ffeb3b;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    h3 {
        color: #fff9c4;
        font-weight: 600;
    }
    
    /* Metric Cards - Farm Fresh Design */
    .stMetric { 
        background: linear-gradient(135deg, rgba(139, 195, 74, 0.25) 0%, rgba(104, 159, 56, 0.25) 100%);
        padding: 20px; 
        border-radius: 15px; 
        border: 2px solid rgba(205, 220, 57, 0.4);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.4);
        border-color: rgba(255, 235, 59, 0.6);
    }
    
    .stMetric label {
        color: #ffeb3b !important;
        font-weight: 600;
        font-size: 0.95rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: #fff !important;
        font-weight: 800;
        font-size: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    /* Sidebar - Farmer's Dashboard */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #33691e 0%, #558b2f 50%, #689f38 100%);
        border-right: 3px solid rgba(205, 220, 57, 0.3);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #f1f8e9;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: #ffeb3b;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    /* Input Fields - Natural Look */
    .stTextInput input, 
    .stNumberInput input,
    .stSelectbox select {
        background-color: rgba(255, 255, 255, 0.15) !important;
        color: #fff !important;
        border: 2px solid rgba(205, 220, 57, 0.5) !important;
        border-radius: 10px !important;
        font-weight: 500;
        padding: 10px !important;
    }
    
    .stTextInput input:focus, 
    .stNumberInput input:focus,
    .stSelectbox select:focus {
        border-color: #ffeb3b !important;
        box-shadow: 0 0 15px rgba(255, 235, 59, 0.3) !important;
    }
    
    /* Buttons - Harvest Action */
    .stButton button {
        background: linear-gradient(135deg, #fdd835 0%, #f9a825 100%);
        color: #1b5e20;
        font-weight: 700;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        box-shadow: 0 6px 12px rgba(249, 168, 37, 0.4);
        transition: all 0.3s ease;
        width: 100%;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-size: 1.1rem;
    }
    
    .stButton button:hover {
        background: linear-gradient(135deg, #ffeb3b 0%, #fdd835 100%);
        box-shadow: 0 8px 20px rgba(255, 235, 59, 0.5);
        transform: translateY(-3px);
    }
    
    /* DataFrame Styling */
    .stDataFrame {
        background-color: rgba(255, 255, 255, 0.08);
        border-radius: 15px;
        overflow: hidden;
        border: 2px solid rgba(205, 220, 57, 0.3);
    }
    
    /* Alert Boxes - Farm Notifications */
    .stSuccess {
        background: linear-gradient(135deg, rgba(139, 195, 74, 0.2) 0%, rgba(104, 159, 56, 0.2) 100%);
        border-left: 5px solid #8bc34a;
        border-radius: 10px;
        padding: 1rem;
        color: #f1f8e9;
    }
    
    .stInfo {
        background: linear-gradient(135deg, rgba(33, 150, 243, 0.2) 0%, rgba(25, 118, 210, 0.2) 100%);
        border-left: 5px solid #2196f3;
        border-radius: 10px;
        padding: 1rem;
        color: #e3f2fd;
    }
    
    .stWarning {
        background: linear-gradient(135deg, rgba(255, 152, 0, 0.2) 0%, rgba(245, 124, 0, 0.2) 100%);
        border-left: 5px solid #ff9800;
        border-radius: 10px;
        padding: 1rem;
        color: #fff3e0;
    }
    
    .stError {
        background: linear-gradient(135deg, rgba(244, 67, 54, 0.2) 0%, rgba(229, 57, 53, 0.2) 100%);
        border-left: 5px solid #f44336;
        border-radius: 10px;
        padding: 1rem;
        color: #ffebee;
    }
    
    /* Radio Buttons */
    .stRadio > label {
        color: #fff9c4 !important;
        font-weight: 600;
    }
    
    .stRadio div[role="radiogroup"] {
        background: rgba(255, 255, 255, 0.1);
        padding: 10px;
        border-radius: 10px;
    }
    
    /* Slider */
    .stSlider > label {
        color: #fff9c4 !important;
        font-weight: 600;
    }
    
    /* Divider */
    hr {
        border-color: rgba(205, 220, 57, 0.4);
        margin: 2rem 0;
        border-width: 2px;
    }
    
    /* Golden Trophy Card */
    .trophy-card {
        background: linear-gradient(135deg, #ffd700 0%, #ffed4e 50%, #fbc02d 100%);
        padding: 2rem;
        border-radius: 20px;
        color: #1b5e20;
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        margin: 1.5rem 0;
        border: 2px solid #f9a825;
        position: relative;
        overflow: hidden;
    }
    
    .trophy-card h1 {
        color: #1b5e20 !important;
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0.5rem 0;
        text-shadow: none !important; /* Removes the blurry shadow */
        background: none !important;
        -webkit-text-fill-color: #1b5e20 !important;
    }

    .trophy-card h2 {
        color: #2e7d32 !important;
        font-size: 1.2rem;
        font-weight: 600;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: none !important;
    }
    
    .trophy-card::before {
        content: "🏆";
        position: absolute;
        font-size: 15rem;
        opacity: 0.15;
        right: -40px;
        top: -40px;
        transform: rotate(-15deg);
    }
    
    /* Info Card - Farm Statistics */
    .info-card {
        background: linear-gradient(135deg, rgba(139, 195, 74, 0.15) 0%, rgba(104, 159, 56, 0.15) 100%);
        border-left: 5px solid #8bc34a;
        border-right: 5px solid #689f38;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        color: #f1f8e9;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Stats Card */
    .stats-card {
        background: linear-gradient(135deg, rgba(255, 235, 59, 0.15) 0%, rgba(253, 216, 53, 0.15) 100%);
        border: 2px solid rgba(255, 235, 59, 0.3);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        color: #fff9c4;
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.05);
        padding: 10px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(139, 195, 74, 0.2);
        color: #ffeb3b;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #fdd835 0%, #f9a825 100%);
        color: #1b5e20;
    }
    
    /* Download Button */
    .stDownloadButton button {
        background: linear-gradient(135deg, #8bc34a 0%, #689f38 100%);
        color: white;
        font-weight: 600;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- ANIMATED HEADER ---
st.markdown("""
<div style="text-align: center; padding: 2rem 0 1rem 0;">
    <h1 style="font-size: 3.5rem; margin-bottom: 0;">🌾 किसान लाभ अनुकूलक</h1>
    <h1 style="font-size: 3rem; margin-top: 0;">Kisan Profit Optimizer</h1>
    <p style="color: #ffeb3b; font-size: 1.3rem; font-weight: 500;">
        Find the Most Profitable Market for Your Harvest Across India 🇮🇳
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# --- SIDEBAR: THE FARMER'S INPUT ---
st.sidebar.markdown("## 📍 Farm Location")

address = st.sidebar.text_input(
    "🏘️ Your Village/City", 
    "Nashik",
    help="Enter your village or city name"
)

st.sidebar.markdown("")

# Fuel Section
st.sidebar.markdown("### ⛽ Vehicle & Fuel Details")
fuel_type = st.sidebar.radio(
    "Fuel Type", 
    ["Diesel 🚜", "Petrol 🚗", "CNG 🚌", "LPG 🛻"], 
    horizontal=False
)

# Clean fuel type for processing
fuel_type_clean = fuel_type.split()[0]

default_prices = {"Diesel": 94.0, "Petrol": 106.0, "CNG": 89.0, "LPG": 65.0}
user_price = st.sidebar.number_input(
    f"💰 {fuel_type_clean} Price (₹/L)", 
    value=default_prices[fuel_type_clean], 
    min_value=50.0,
    max_value=200.0,
    step=0.5,
    help="Current fuel price in your area"
)

mileage = st.sidebar.slider(
    "🚚 Vehicle Mileage (km/L)", 
    min_value=5, 
    max_value=30, 
    value=15,
    help="Your vehicle's fuel efficiency"
)

st.sidebar.markdown("---")
st.sidebar.markdown("## 🌾 Crop Information")

crop_list = load_crops()
commodity = st.sidebar.selectbox(
    "🔍 Select Your Crop", 
    crop_list, 
    index=crop_list.index("Tomato") if "Tomato" in crop_list else 0,
    help="Start typing to search"
)

quantity = st.sidebar.number_input(
    "⚖️ Quantity (kg)", 
    min_value=100, 
    max_value=50000, 
    value=1000, 
    step=100,
    help="Total quantity to sell"
)

st.sidebar.markdown("---")

# --- MAIN LOGIC ---
if st.sidebar.button("🔍 FIND BEST MARKET", use_container_width=True):
    
    with st.spinner(f"📍 Locating **{address}**..."):
        loc_data = get_location_details(address)
        
    if not loc_data:
        st.error("❌ **Location not found!** Try adding State/District (e.g., 'Nashik, Maharashtra')")
    else:
        st.success(f"✅ **Farm Location:** {loc_data['address']}")
        
        # Configuration Card
        st.markdown(f"""
        <div class="info-card">
            <h3 style="margin-top: 0; color: #ffeb3b;">📋 Your Configuration</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem;">
                <div>
                    <strong style="color: #fdd835;">🌾 Crop:</strong> {commodity}<br>
                    <strong style="color: #fdd835;">⚖️ Quantity:</strong> {quantity:,} kg
                </div>
                <div>
                    <strong style="color: #fdd835;">⛽ Fuel:</strong> {fuel_type_clean} @ ₹{user_price}/L<br>
                    <strong style="color: #fdd835;">🚚 Mileage:</strong> {mileage} km/L
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.spinner(f"💰 Analyzing markets across India for **{commodity}**... This may take a moment."):
            results = calculate_profit(
                commodity=commodity,
                farm_coords=loc_data['coords'],
                quantity_kg=quantity,
                mileage=mileage,
                fuel_price=user_price
            )
            
            if results is not None and not results.empty:
                best = results.iloc[0]
                
                st.markdown("---")
                
                # GOLDEN TROPHY CARD - FIXED FORMATTING
                st.markdown(f"""
                <div class="trophy-card">
                    <h2 style="margin:0; color:#1b5e20; font-size: 1.2rem; text-transform: uppercase; letter-spacing: 1px; font-weight: 700;">🏆 MOST PROFITABLE MARKET</h2>
                    <h1 style="margin:0.8rem 0 0.3rem 0; color:#1b5e20; font-size: 2rem; line-height: 1.3; word-wrap: break-word; overflow-wrap: break-word;">{best['market']}</h1>
                    <p style="margin:0 0 1rem 0; color:#2e7d32; font-size: 1.1rem; font-weight: 600;">{best['state']}</p>
                    <div style="margin-top: 1.2rem; padding-top: 1.2rem; border-top: 3px solid rgba(27, 94, 32, 0.3);">
                        <h2 style="margin: 0; color: #1b5e20; font-size: 1.8rem; font-weight: 800;">Net Profit: ₹{best['net_profit']:,.0f}</h2>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("")
                
                # KEY METRICS
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "💰 Net Profit", 
                        f"₹{best['net_profit']:,.0f}"
                    )
                
                with col2:
                    st.metric(
                        "📍 Distance", 
                        f"{best['distance_km']} km"
                    )
                
                with col3:
                    st.metric(
                        "💵 Market Price", 
                        f"₹{best['modal_price']}/q"
                    )
                
                with col4:
                    st.metric(
                        "⛽ Fuel Cost", 
                        f"₹{best['fuel_cost']:,.0f}"
                    )
                
                st.markdown("---")
                
                # TABS FOR DIFFERENT VIEWS
                tab1, tab2, tab3 = st.tabs(["📊 Visual Analysis", "📋 Market Comparison", "💡 Insights"])
                
                with tab1:
                    st.markdown("### 📊 Market Analysis Charts")
                    
                    # Row 1: Profit Comparison
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Top 10 Markets by Profit
                        fig_profit = go.Figure()
                        
                        top_10 = results.head(10)
                        # Reverse order so the highest is at the top
                        top_10 = top_10.iloc[::-1]
                        
                        fig_profit.add_trace(go.Bar(
                            y=top_10['market'],
                            x=top_10['net_profit'],
                            orientation='h',
                            marker=dict(
                                color='#8bc34a', # Clean green
                                line=dict(color='#1b5e20', width=1)
                            ),
                            text=[f"₹{val:,.0f}" for val in top_10['net_profit']],
                            textposition='outside', # Puts text next to bar, not inside
                            hovertemplate='<b>%{y}</b><br>Profit: ₹%{x:,.0f}<extra></extra>'
                        ))
                        
                        fig_profit.update_layout(
                            title="🏆 Top 10 Markets by Net Profit",
                            xaxis_title="Net Profit (₹)",
                            yaxis_title="", # Hide y-axis title for cleaner look
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color='#fff9c4', size=12),
                            title_font=dict(size=16, color='#ffeb3b', family='Poppins'),
                            height=450,
                            showlegend=False,
                            bargap=0.3, # <--- THIS FIXES THE FAT BARS
                            margin=dict(l=10, r=10, t=60, b=20),
                            yaxis=dict(automargin=True) # Prevents labels from cutting off
                        )
                        
                        fig_profit.update_xaxes(
                            gridcolor='rgba(255, 255, 255, 0.1)',
                            showgrid=True
                        )
                        
                        st.plotly_chart(fig_profit, use_container_width=True)
                    
                    with col2:
                        # Price vs Distance Scatter
                        fig_scatter = go.Figure()
                        
                        fig_scatter.add_trace(go.Scatter(
                            x=results['distance_km'],
                            y=results['modal_price'],
                            mode='markers',
                            marker=dict(
                                size=15, # Fixed nice size
                                color=results['net_profit'],
                                colorscale='Viridis',
                                showscale=True,
                                line=dict(width=1, color='#fff'),
                                colorbar=dict(
                                    title=dict(text="Net Profit", font=dict(color='#fff')),
                                    tickfont=dict(color='#fff'),
                                    thickness=15
                                )
                            ),
                            text=results['market'],
                            hovertemplate='<b>%{text}</b><br>Distance: %{x:.1f} km<br>Price: ₹%{y}/q<extra></extra>'
                        ))
                        
                        fig_scatter.update_layout(
                            title="💹 Price vs Distance Analysis",
                            xaxis_title="Distance (km)",
                            yaxis_title="Price (₹/quintal)",
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color='#fff9c4', size=12),
                            title_font=dict(size=16, color='#ffeb3b', family='Poppins'),
                            height=450,
                            margin=dict(l=20, r=20, t=60, b=20)
                        )
                        
                        fig_scatter.update_xaxes(gridcolor='rgba(255, 255, 255, 0.1)')
                        fig_scatter.update_yaxes(gridcolor='rgba(255, 255, 255, 0.1)')
                        
                        st.plotly_chart(fig_scatter, use_container_width=True)
                    
                    # Row 2: Additional Charts
                    col3, col4 = st.columns(2)
                    
                    with col3:
                        # Fuel Cost Comparison
                        fig_fuel = go.Figure()
                        
                        top_10_fuel = results.head(10)
                        
                        fig_fuel.add_trace(go.Bar(
                            x=top_10_fuel['market'],
                            y=top_10_fuel['fuel_cost'],
                            marker=dict(
                                color='#ff9800',
                                line=dict(color='#e65100', width=1)
                            ),
                            text=[f"₹{val:,.0f}" for val in top_10_fuel['fuel_cost']],
                            textposition='auto',
                            hovertemplate='<b>%{x}</b><br>Fuel Cost: ₹%{y:,.0f}<extra></extra>'
                        ))
                        
                        fig_fuel.update_layout(
                            title="⛽ Fuel Cost (Top 10 Markets)",
                            xaxis_title="",
                            yaxis_title="Fuel Cost (₹)",
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color='#fff9c4', size=12),
                            title_font=dict(size=16, color='#ffeb3b', family='Poppins'),
                            height=400,
                            showlegend=False,
                            bargap=0.4, # <--- Fixes fat bars here too
                            margin=dict(l=20, r=20, t=60, b=80)
                        )
                        
                        fig_fuel.update_yaxes(gridcolor='rgba(255, 255, 255, 0.1)')
                        
                        st.plotly_chart(fig_fuel, use_container_width=True)
                    
                    with col4:
                        # State-wise Pie Chart
                        state_counts = results['state'].value_counts().head(8)
                        
                        fig_pie = go.Figure()
                        
                        fig_pie.add_trace(go.Pie(
                            labels=state_counts.index,
                            values=state_counts.values,
                            hole=0.4,
                            marker=dict(
                                colors=['#8bc34a', '#fdd835', '#66bb6a', '#ffeb3b', '#9ccc65'],
                                line=dict(color='#1b5e20', width=2)
                            ),
                            textposition='inside',
                            textinfo='label+percent',
                            hovertemplate='<b>%{label}</b><br>%{value} Markets<extra></extra>'
                        ))
                        
                        fig_pie.update_layout(
                            title="🗺️ Markets by State",
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color='#fff9c4', size=12),
                            title_font=dict(size=16, color='#ffeb3b', family='Poppins'),
                            height=400,
                            showlegend=True,
                            legend=dict(font=dict(color='#fff')),
                            margin=dict(l=20, r=20, t=60, b=20)
                        )
                        
                        st.plotly_chart(fig_pie, use_container_width=True)
                
                with tab2:
                    st.markdown("### 📋 Complete Market Comparison Table")
                    
                    # Format the dataframe
                    display_df = results.copy()
                    display_df['modal_price'] = display_df['modal_price'].apply(lambda x: f"₹{x:.0f}/q")
                    display_df['distance_km'] = display_df['distance_km'].apply(lambda x: f"{x:.1f} km")
                    display_df['fuel_cost'] = display_df['fuel_cost'].apply(lambda x: f"₹{x:,.0f}")
                    display_df['net_profit'] = display_df['net_profit'].apply(lambda x: f"₹{x:,.0f}")
                    
                    display_df.columns = ['Market Name', 'State', 'Price/Quintal', 'Distance', 'Fuel Cost', 'Net Profit']
                    
                    st.dataframe(
                        display_df,
                        use_container_width=True,
                        hide_index=True,
                        height=500
                    )
                    
                    # Download Button
                    csv = results.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Full Data (CSV)",
                        data=csv,
                        file_name=f"{commodity}_market_analysis.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                with tab3:
                    st.markdown("### 💡 Key Insights & Recommendations")
                    
                    # Calculate insights
                    avg_profit = results['net_profit'].mean()
                    max_profit = results['net_profit'].max()
                    min_profit = results['net_profit'].min()
                    avg_distance = results['distance_km'].mean()
                    max_distance = results['distance_km'].max()
                    min_distance = results['distance_km'].min()
                    avg_price = results['modal_price'].mean()
                    highest_price = results['modal_price'].max()
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown(f"""
                        <div class="stats-card">
                            <h3 style="color: #fdd835; margin-top: 0;">📈 Profit Analysis</h3>
                            <p><strong>Average Profit:</strong> ₹{avg_profit:,.0f}</p>
                            <p><strong>Best Profit:</strong> ₹{max_profit:,.0f}</p>
                            <p><strong>Lowest Profit:</strong> ₹{min_profit:,.0f}</p>
                            <p><strong>Profit Range:</strong> ₹{max_profit - min_profit:,.0f}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown(f"""
                        <div class="stats-card">
                            <h3 style="color: #fdd835; margin-top: 0;">🛣️ Distance Metrics</h3>
                            <p><strong>Average Distance:</strong> {avg_distance:.1f} km</p>
                            <p><strong>Nearest Market:</strong> {min_distance:.1f} km</p>
                            <p><strong>Farthest Market:</strong> {max_distance:.1f} km</p>
                            <p><strong>Total Markets:</strong> {len(results)}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col3:
                        st.markdown(f"""
                        <div class="stats-card">
                            <h3 style="color: #fdd835; margin-top: 0;">💰 Price Analysis</h3>
                            <p><strong>Average Price:</strong> ₹{avg_price:.0f}/q</p>
                            <p><strong>Highest Price:</strong> ₹{highest_price:.0f}/q</p>
                            <p><strong>Price at Best Market:</strong> ₹{best['modal_price']:.0f}/q</p>
                            <p><strong>States Covered:</strong> {results['state'].nunique()}</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("")
                    
                    # Recommendations
                    st.markdown("#### 🎯 Smart Recommendations")
                    
                    # Find best nearby market (within 100km)
                    nearby = results[results['distance_km'] <= 100]
                    
                    if not nearby.empty:
                        best_nearby = nearby.iloc[0]
                        st.success(f"""
                        **🚜 Best Nearby Option (≤100km):** {best_nearby['market']}, {best_nearby['state']}  
                        - Distance: {best_nearby['distance_km']} km  
                        - Profit: ₹{best_nearby['net_profit']:,.0f}  
                        - *Save time with this nearby profitable option!*
                        """)
                    
                    # Check if best market is far
                    if best['distance_km'] > 200:
                        st.warning(f"""
                        **⚠️ Travel Advisory:** The best market is {best['distance_km']} km away.  
                        Consider:
                        - Sharing transport with other farmers to split costs
                        - Planning the trip during off-peak hours
                        - Checking road conditions before departure
                        """)
                    
                    # Price comparison
                    if best['modal_price'] > avg_price * 1.2:
                        st.info(f"""
                        **💎 Premium Price Alert:** The best market offers {((best['modal_price']/avg_price - 1) * 100):.1f}% above average price!  
                        This is an excellent opportunity for maximum returns.
                        """)
                    
                    # Efficiency tip
                    potential_savings = (results.iloc[0]['net_profit'] - results.iloc[-1]['net_profit'])
                    st.info(f"""
                    **💡 Efficiency Tip:** Choosing the best market over the worst can increase your profit by **₹{potential_savings:,.0f}**! That's a {((potential_savings / results.iloc[-1]['net_profit']) * 100):.1f}% improvement!
                    """)
                
            else:
                st.warning(f"""
                ⚠️ **No markets found selling {commodity} today.**
                
                **Suggestions:**
                - Try popular crops: Onion, Tomato, Potato, Rice, Wheat
                - Verify crop name spelling
                - Market data might be temporarily unavailable
                - Contact your local Krishi Vigyan Kendra for assistance
                """)

# --- FOOTER ---
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, rgba(139, 195, 74, 0.1) 0%, rgba(104, 159, 56, 0.1) 100%); border-radius: 15px; margin-top: 2rem;">
    <h2 style="color: #ffeb3b; margin-top: 0;">🌾 Kisan Profit Optimizer</h2>
    <p style="color: #fff9c4; font-size: 1.1rem; margin: 1rem 0;">
        Empowering Farmers with Data-Driven Market Intelligence
    </p>
    <p style="color: #8bc34a; font-size: 0.95rem;">
        Developed with ❤️ for Indian Agriculture | जय किसान 🇮🇳
    </p>
    <p style="color: #689f38; font-size: 0.85rem; margin-top: 1rem;">
        Making farming profitable, one harvest at a time
    </p>
</div>
""", unsafe_allow_html=True)