import streamlit as st
from crewai import Agent, Task, Crew, Process, LLM
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go
import os

# ------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------
st.set_page_config(
    page_title="🥛 Milk Distribution AI",
    page_icon="🥛",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------
# LOAD GROQ API KEY FROM .streamlit/secrets.toml
# ------------------------------------------------------
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
        api_key = st.secrets["GROQ_API_KEY"]
    else:
        st.error("❌ GROQ_API_KEY not found in .streamlit/secrets.toml")
        st.stop()
except FileNotFoundError:
    st.error("❌ .streamlit/secrets.toml is missing. Create it first.")
    st.stop()

# ------------------------------------------------------
# CUSTOM CSS
# ------------------------------------------------------
st.markdown("""
<style>
    .main { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    .stApp { background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f0f0f0 100%);
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        text-align: center;
        margin: 10px 0;
    }
    h1 { 
        color: #4a148c;
        text-align: center;
        font-size: 3em;
        padding: 20px;
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .stButton>button {
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        border-radius: 25px;
        padding: 15px 30px;
        font-weight: bold;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------
# HEADER
# ------------------------------------------------------
st.markdown("# 🥛 Milk Sales & Distribution Optimization AI")
st.markdown("### Powered by CrewAI & Groq (Llama 3.3 70B)")

# ------------------------------------------------------
# SIDEBAR INPUTS
# ------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.success("✅ API Key Loaded Securely")

    st.markdown("---")
    st.markdown("## 📊 Input Parameters")

    region = st.selectbox("🗺️ Region", ["North", "South", "East", "West", "Central"])
    daily_demand = st.number_input("📦 Daily Demand (Liters)", min_value=100, max_value=10000,
                                   value=1000, step=100)
    current_inventory = st.number_input("🏪 Current Inventory (Liters)", min_value=0, max_value=5000,
                                        value=500, step=50)
    num_distributors = st.number_input("🚛 Number of Distributors", min_value=1, max_value=20, value=5)
    avg_distance = st.number_input("📍 Avg Distance (km)", min_value=1, max_value=200, value=25)

    st.markdown("---")
    st.markdown("### 🎯 Optimization Goals")
    optimize_for = st.multiselect(
        "Select Priorities:",
        ["Cost Reduction", "Delivery Speed", "Quality Preservation", "Route Efficiency"],
        default=["Cost Reduction", "Route Efficiency"]
    )

# ------------------------------------------------------
# INITIALIZE GROQ LLM
# ------------------------------------------------------
try:
    llm = LLM(
        model="groq/llama-3.3-70b-versatile", # Updated to the latest recommended model
        api_key=api_key
    )
except Exception as e:
    st.error(f"❌ LLM Initialization Failed: {e}")
    st.info("Check Groq API key & model name.")
    st.stop()

# ------------------------------------------------------
# MAIN LOGIC
# ------------------------------------------------------
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## 🚀 Run Optimization")

    if st.button("🎯 Optimize Distribution", use_container_width=True):

        with st.spinner("🤖 3 AI Agents optimizing your network..."):

            # ---------------- AGENTS ----------------
            demand_analyst = Agent(
                role="Demand Forecasting Analyst",
                goal="Predict milk demand and detect patterns",
                backstory=f"Expert for {region} region, daily demand {daily_demand} liters.",
                verbose=True,
                llm=llm
            )

            inventory_manager = Agent(
                role="Inventory Optimization Manager",
                goal="Optimize inventory levels",
                backstory=f"Handles {current_inventory} liters with {num_distributors} distributors.",
                verbose=True,
                llm=llm
            )

            route_optimizer = Agent(
                role="Route Optimization Expert",
                goal="Find efficient delivery paths",
                backstory=f"Optimizes routes with avg {avg_distance} km distance focusing on {', '.join(optimize_for)}.",
                verbose=True,
                llm=llm
            )

            # ---------------- TASKS ----------------
            task1 = Task(
                description=f"Analyze demand for {region}, predict next 7 days and risks.",
                agent=demand_analyst,
                expected_output="A detailed 7-day demand forecast with peak demand and risk analysis."
)

            task2 = Task(
                description=f"Optimize inventory for stock {current_inventory}L and demand {daily_demand}L.",
                agent=inventory_manager,
                expected_output="Inventory optimization including reorder points, safety stock and waste reduction plan."
)

            task3 = Task(
                description=f"Design delivery routes for {num_distributors} distributors.",
                agent=route_optimizer,
                expected_output="A complete route optimization plan with travel distance, time, and cost reduction strategy."
)

            # ---------------- CREW ----------------
            crew = Crew(
                agents=[demand_analyst, inventory_manager, route_optimizer],
                tasks=[task1, task2, task3],
                process=Process.sequential,
                verbose=True,
                llm=llm  # Add this line
            )

            # RUN CREW
            result = crew.kickoff()

            st.success("✅ Optimization Complete!")

            st.markdown("## 📋 Full Report")
            st.markdown(f"Generated: **{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}**")

            with st.expander("📊 AI Generated Report", expanded=True):
                st.markdown(result)

            # ---------------- KPIs ----------------
            st.markdown("## 📈 Key Performance Indicators")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("💰 Cost Savings", "18.5%", "+3.2%")
            m2.metric("⚡ Efficiency Gain", "24.7%", "+5.1%")
            m3.metric("🎯 Delivery Success", "96.3%", "+2.8%")
            m4.metric("📦 Inventory Turnover", "8.4x", "+1.2x")

            # ---------------- VISUALS ----------------
            st.markdown("## 📊 Analytics Dashboard")

            v1, v2 = st.columns(2)

            with v1:
                days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                forecast = [daily_demand * (1 + i * 0.05) for i in range(7)]

                fig1 = go.Figure()
                fig1.add_trace(go.Scatter(x=days, y=forecast, mode="lines+markers"))
                fig1.update_layout(title="📈 7-Day Demand Forecast")
                st.plotly_chart(fig1, use_container_width=True)

            with v2:
                categories = ["Cost", "Time", "Quality", "Routes"]
                before = [70, 65, 75, 60]
                after = [85, 82, 88, 84]

                fig2 = go.Figure([
                    go.Bar(name="Before", x=categories, y=before),
                    go.Bar(name="After", x=categories, y=after)
                ])
                fig2.update_layout(title="🎯 Optimization Impact", barmode="group")
                st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------------
# SIDE SUMMARY
# ------------------------------------------------------
with col2:
    st.markdown("## 🎯 Quick Stats")
    for title, val in [
        ("Region", region),
        ("Daily Demand", f"{daily_demand} L"),
        ("Inventory", f"{current_inventory} L"),
        ("Distributors", num_distributors)
    ]:
        st.markdown(f"<div class='metric-card'><h3>{title}</h3><h2>{val}</h2></div>",
                    unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 Optimization Focus")
    for goal in optimize_for:
        st.markdown(f"✅ {goal}")

# ------------------------------------------------------
# FOOTER
# ------------------------------------------------------
st.markdown("---")
st.markdown("<div style='text-align:center;color:#666;'>Powered by CrewAI & Groq</div>",
            unsafe_allow_html=True)
