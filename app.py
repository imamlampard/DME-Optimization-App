import streamlit as st
import pandas as pd
from techno_economics import TechnoEconomicModel as tem

st.set_page_config(page_title="AI Boundary-Driven DME Optimizer", layout="wide")

st.title("⚗️ Boundary-Driven DME Supply Chain Optimization")
st.markdown("Integrating Liquid-Phase Kinetics (Gierse et al., 2023) with Global TEA (Liu et al., 2026)")

col1, col2 = st.columns([1, 1])

# --- Chemical Process Parameters (Origin: Australia) ---
with col1:
    st.header("1. Chemical Reactor & Process")
    st.caption("Adjust thermodynamic and design constraints")
    
    feed_purity = st.selectbox("Feed Purity", ["Crude Methanol (50% Water)", "Pure Methanol"])
    process_type = st.selectbox("Process Architecture", ["P2 (Stand-alone Reactive Distillation)", "P4 (Reactive Distillation + Side Reactor)"])
    catalyst_temp = st.radio("Catalyst Type & Max Temperature", ["130 °C (A36 Catalyst)", "160 °C (C400 Catalyst)"])
    
    # Automatically set pressure based on Temperature to keep liquid phase
    if catalyst_temp == "130 °C (A36 Catalyst)":
        st.info("💡 Required System Pressure: **47 bar** (To maintain liquid phase)")
    else:
        st.info("💡 Required System Pressure: **76 bar** (To maintain liquid phase)")

# --- Economic & Destination Parameters (Rotterdam) ---
with col2:
    st.header("2. Economics & Destination")
    st.caption("Global transport and destination boundary conditions")
    
    wacc = st.slider("WACC (Cost of Capital) [%]", 2.0, 15.0, 8.0) / 100
    steam_cost = st.slider("Steam Cost [EUR/kWh_thermal]", 0.01, 0.10, 0.03)
    c_transport = st.slider("Shipping to Rotterdam [EUR/kg H2]", 0.1, 1.5, 0.5)
    c_decompose = st.slider("Steam Reforming Cost [EUR/kg H2]", 0.5, 2.5, 1.2)

st.divider()

# --- Run Simulation & Calculations ---
# 1. Chemical Simulation
q_heat, cat_mass, efficiency = tem.simulate_chemical_process(catalyst_temp, feed_purity, process_type)

# 2. Economic Calculation
crf = tem.calculate_crf(wacc, 25)
lcof_dme = tem.calculate_lcof(crf, base_capex=1200, cat_mass=cat_mass, q_heat=q_heat, 
                              elec_cost=0.05, steam_cost=steam_cost, capacity_factor=0.9, efficiency=efficiency)

# Convert LCOF DME (EUR/kWh) to Cost per kg of H2 delivered (EUR/kg H2)
# 8 kWh/kg LHV for DME * 5.5 kg DME required per 1 kg H2
c_compose = (lcof_dme * 8.0) * 5.5  

total_hydrogen_cost = tem.calculate_transport_cost(c_compose, c_transport, c_decompose)

# --- Results Display ---
st.subheader("📊 Optimization Results")

res_col1, res_col2, res_col3 = st.columns(3)

with res_col1:
    st.metric(label="Process Heat Demand", value=f"{q_heat} kWh/t", delta="- Lower is better", delta_color="inverse")
with res_col2:
    st.metric(label="Required Catalyst Mass", value=f"{cat_mass} Tons", delta=f"Efficiency: {efficiency*100}%")
with res_col3:
    st.error(f"Final H2 Cost (Rotterdam): € {total_hydrogen_cost:.2f} / kg H2")

# Visualization
st.markdown("### Cost Breakdown of Final Delivered Hydrogen")
df_costs = pd.DataFrame({
    "Component": ["Production (Australia)", "Shipping (Ocean)", "Reforming (Rotterdam)"],
    "Cost (EUR/kg H2)": [c_compose, c_transport, c_decompose]
})
st.bar_chart(df_costs.set_index("Component"), color="#1f77b4")