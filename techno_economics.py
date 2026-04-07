import numpy as np

class TechnoEconomicModel:
    """
    Combined Chemical Process & Techno-Economic Model
    Based on Gierse et al. (2023) and Liu et al. (2026)
    """

    @staticmethod
    def simulate_chemical_process(catalyst_temp, feed_purity, process_type):
        """
        Simulates the chemical process based on Gierse et al. (2023)
        Returns: Heat Demand (kWh/t_DME), Catalyst Mass (t), Conversion Efficiency
        """
        # Base efficiencies and heat demands extracted from the paper's data tables
        if process_type == "P2 (Stand-alone Reactive Distillation)":
            if feed_purity == "Pure Methanol":
                if catalyst_temp == "130 °C (A36 Catalyst)":
                    q_heat = 897; cat_mass = 40.4; efficiency = 0.85
                else: # 160 °C (C400)
                    q_heat = 569; cat_mass = 17.2; efficiency = 0.92
            else: # Crude Methanol (50% Water)
                if catalyst_temp == "130 °C (A36 Catalyst)":
                    q_heat = 1515; cat_mass = 56.8; efficiency = 0.75
                else: # 160 °C (C400)
                    q_heat = 914; cat_mass = 26.4; efficiency = 0.88
                    
        else: # P4 (Reactive Distillation + Side Reactor)
            if feed_purity == "Pure Methanol":
                if catalyst_temp == "130 °C (A36 Catalyst)":
                    q_heat = 727; cat_mass = 33.7; efficiency = 0.88
                else: # 160 °C (C400)
                    q_heat = 317; cat_mass = 8.3; efficiency = 0.95
            else: # Crude Methanol
                if catalyst_temp == "130 °C (A36 Catalyst)":
                    q_heat = 1555; cat_mass = 38.4; efficiency = 0.78
                else: # 160 °C (C400)
                    q_heat = 716; cat_mass = 19.1; efficiency = 0.91

        return q_heat, cat_mass, efficiency

    @staticmethod
    def calculate_crf(wacc: float, lifetime: int) -> float:
        if wacc == 0: return 1 / lifetime
        return (wacc * (1 + wacc)**lifetime) / (((1 + wacc)**lifetime) - 1)

    @staticmethod
    def calculate_lcof(crf, base_capex, cat_mass, q_heat, elec_cost, steam_cost, capacity_factor, efficiency):
        """
        Calculates LCOF considering the chemical simulation outputs
        """
        # Adjust CAPEX based on catalyst mass (larger reactors cost more)
        adjusted_capex = base_capex * (1 + (cat_mass / 100)) 
        
        # Calculate FOC (Fixed Operating Cost)
        foc = adjusted_capex * 0.03 
        
        # Calculate VOC based on Heat Demand (Steam) and minor Electricity
        # converting Q_heat (kWh/t) to cost per kg DME
        voc_steam_per_kg = (q_heat / 1000) * steam_cost
        voc_elec_per_kg = 0.05 * elec_cost # Assumed flat 0.05 kWh/kg electricity for pumps
        voc_total_per_kg = voc_steam_per_kg + voc_elec_per_kg
        
        # Convert VOC to EUR/kWh_fuel (Assuming 8.0 kWh/kg LHV for DME)
        voc_per_kwh = voc_total_per_kg / 8.0
        
        annual_hours = 8760
        capital_component = (crf * adjusted_capex + foc) / (annual_hours * capacity_factor * efficiency)
        
        lcof = capital_component + voc_per_kwh + 0.005 # 0.005 is REPEX
        return lcof

    @staticmethod
    def calculate_transport_cost(c_compose, c_transport, c_decompose):
        # 5.5 kg of DME is needed to deliver approx 1 kg of H2
        return c_compose + c_transport + c_decompose