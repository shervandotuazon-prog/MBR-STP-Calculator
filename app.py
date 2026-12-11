c_left, c_right = st.columns(2)

with c_left:
    st.markdown("**Tank Sizes & Dosing System**")
    results_left = [
        ("EQT required volume", round(eqt_vol, 2), "cu.m"),
        ("Governing Anoxic tank volume", round(gov_anoxic_vol, 2), "cu.m"),
        ("Governing total Aerobic volume", round(gov_aerobic_vol, 2), "cu.m"),
        ("MBR tank required volume", round(mbr_vol, 2), "cu.m"),
        ("Aerobic sludge digester volume (option 1)", round(asd_opt1_vol, 2), "cu.m"),
        ("Aerobic sludge digester volume (option 2)", round(asd_opt2_vol, 2), "cu.m"),
        ("Chlorine contact/clean water tank (30 mins)", round(cct_vol, 2), "cu.m"),
        ("50% liquid caustic dosing rate", round(naoh_50pct_lhr, 3), "L/hr"),
        ("PAC dosing rate @ 10% batch solution", round(pac_10pct_lhr, 3), "L/hr"),
        ("12% liquid NaOCl dosing rate", round(naocl_12pct_lhr, 4), "L/hr"),
        ("Neat liquid defoamer rate (option 1)", round(neat_defoamer_lhr, 4), "L/hr"),
        ("Defoamer Dosing Pump @ 10% Batch Solution (option 2)", round(defoamer_10pct_lhr, 3), "L/hr"),
        ("External carbon dosing pump (option 1 - Molasses)", round(carbon_pump_opt1, 3), "L/hr"),
        ("External carbon dosing pump (option 2 - Acetic Acid)", round(carbon_pump_opt2, 3), "L/hr"),
    ]
    df_res_left = pd.DataFrame(results_left, columns=["Parameter", "Value", "Unit"])
    st.dataframe(df_res_left, use_container_width=True, hide_index=True)

with c_right:
    st.markdown("**Process, Blowers & Sludge Balance**")
    results_right = [
        ("MLR/RAS Recycle ratio", round(design_r, 2), f"ratio ({no3_check})"),
        ("Resulting MBR tank MLSS", round(mbr_mlss, 2), f"mg/L ({mbr_mlss_check})"),
        ("Total return flow (RAS and MLR)", round(q_return, 2), "cu.m/hr"),
        ("Total biological through-flow", round(q_bio_through, 2), "cu.m/hr"),
        ("Total system SRT (Sludge Age)", round(total_system_srt, 2), f"days ({total_srt_check})"),
        ("Aerobic SRT (checking)", round(aerobic_srt, 2), f"days ({aer_srt_check})"),
        ("Total reactor biomass inventory", round(total_biomass_kg, 2), "kg MLSS"),
        ("Biological oxygen demand (AOR)", round(aor_kgd, 2), "kg O2/day"),
        ("Standard oxygen transfer (SOR)", round(sor_kgd, 2), "kg O2/day"),
        ("Fine bubbles aeration airflow", round(fine_bubble_airflow, 2), "Normal cu.m/hr"),
        ("Required MBR membrane area", round(req_mbr_area, 2), "sq.m"),
        ("MBR coarse bubble scouring air", round(mbr_scouring_air, 2), "Normal cu.m/hr"),
        ("Daily WAS pumping volume", round(daily_was_vol, 2), "cu.m/day"),
        ("Dewatered wet sludge cake (22% DS)", round(wet_sludge_cake, 2), "kg/day"),
    ]
    df_res_right = pd.DataFrame(results_right, columns=["Parameter", "Value", "Unit"])
    st.dataframe(df_res_right, use_container_width=True, hide_index=True)

# ==============================================================================
# CIVIL TANK DIMENSIONS TABLE (EXACT EXCEL L:W RATIO BLOCK)
# ==============================================================================
st.subheader("Tank Dimensions (Civil Sizing)")
tank_specs = [
    ("Equalization tank (EQT)", eqt_vol, 1, 3.5, 1.5, 0.5),
    ("Anoxic Tank", gov_anoxic_vol, 1, 4.0, 1.2, 0.5),
    ("Aeration tank", gov_aerobic_vol, 1, 4.5, 2.0, 0.5),
    ("MBR membrane tank", mbr_vol, 1, 3.5, 1.5, 0.5),
    ("Aerobic sludge digester opt. 1", asd_opt1_vol, 1, 4.0, 1.5, 0.5),
    ("Aerobic sludge digester opt. 2", asd_opt2_vol, 1, 4.0, 1.5, 0.5),
    ("Chlorine contact/clean water tank", cct_vol, 1, 2.5, 4.0, 0.5),
]
civil_rows = []
for name, vol, trains, hw, lw, fb in tank_specs:
    w_exact = math.sqrt(((vol / trains) / hw) / lw)
    l_exact = w_exact * lw
    w_round = math.ceil(w_exact * 10.0) / 10.0
    l_round = math.ceil(l_exact * 10.0) / 10.0
    wall_ht = hw + fb
    prov_vol = trains * w_round * l_round * hw
    civil_rows.append([
        name, round(vol, 2), trains, hw, lw,
        round(w_exact, 2), round(l_exact, 2), w_round, l_round, fb, wall_ht, round(prov_vol, 2)
    ])

df_civil = pd.DataFrame(civil_rows, columns=[
    "Tank unit", "Required volume, cu.m", "Number of trains", "Water depth, m", "L:W ratio",
    "Exact width, m", "Exact length, m", "Rounded width, m", "Rounded length, m",
    "Freeboard, m", "Total wall height, m", "Provided volume, cu.m"
])
st.dataframe(df_civil, use_container_width=True, hide_index=True)

# ==============================================================================
# FULL STEP-BY-STEP CALCULATION SHEET (SECTIONS 1 TO 4 + ALL INTERMEDIATE STEPS)
# ==============================================================================
full_calc_rows = [
    ("1.1 INFLUENT", "Average inflow", round(q_avg, 4), "cu.m/hr"),
    ("1.1 INFLUENT", "Peak inflow", round(q_peak, 4), "cu.m/hr"),
    ("2. POLLUTANT MASS LOAD", "BOD Daily mass load", round(load_bod, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "COD Daily mass load", round(load_cod, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Ammonia (NH3-N) Daily mass load", round(load_nh3, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Reactive Phosphate Daily mass load", round(load_po4, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "TSS Daily mass load", round(load_tss, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Oil and grease Daily mass load", round(load_og, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Surfactants Daily mass load", round(load_mbas, 4), "kg/day"),
    ("3. NET POLLUTANT REMOVED", "BOD removed", round(bod_removed, 4), "kg BOD/day"),
    ("3. NET POLLUTANT REMOVED", "C:N ratio", round(cn_ratio, 4), cn_check),
    ("3. NET POLLUTANT REMOVED", "COD:BOD ratio check", round(cod_bod_ratio, 4), cod_bod_check),
    ("3.1 External carbon dosing", "Anoxic BOD needed", round(anoxic_bod_needed, 4), "kg/day"),
    ("3.1 External carbon dosing", "Supplemental BOD dose required", round(supp_bod_req, 4), "kg BOD/day"),
    ("3.1 External carbon dosing", "External carbon dosing pump Option 1 (Molasses)", round(carbon_pump_opt1, 4), "L/hr"),
    ("3.1 External carbon dosing", "External carbon dosing pump Option 2 (80% Acetic Acid)", round(carbon_pump_opt2, 4), "L/hr"),
    ("4. BIOLOGICAL KINETICS", "Volatile fraction (MLVSS/MLSS)", round(vol_frac, 4), "ratio"),
    ("4. BIOLOGICAL KINETICS", "Design active biomass (MLVSS)", round(mlvss_kgm3, 4), "kg/cu.m"),
    ("4. BIOLOGICAL KINETICS", "Observed sludge yield", round(y_obs, 6), "kg VSS/kg BOD"),
    ("4. BIOLOGICAL KINETICS", "Biological VSS produced", round(bio_vss_kgd, 4), "kg VSS/day"),
    ("4. BIOLOGICAL KINETICS", "Biological TSS produced", round(bio_tss_kgd, 4), "kg TSS/day"),
    ("4. BIOLOGICAL KINETICS", "Specific nitrification rate (SNR)", round(snr, 6), "kg NH3-N/MLVSS.day"),
    ("4. BIOLOGICAL KINETICS", "Volumetric nitrification rate", round(vol_snr, 6), "kg NH3-N/cu.m.day"),
    ("4. BIOLOGICAL KINETICS", "Specific denitrification rate (SDNR)", round(sdnr, 6), "kg NO3-N/MLVSS.day"),
    ("4. BIOLOGICAL KINETICS", "Volumetric denitrification rate", round(vol_sdnr, 6), "kg NO3-N/cu.m.day"),
    ("NITROGEN & RECYCLE", "Nitrogen used for cell growth", round(n_cell_growth, 4), "mg/L"),
    ("NITROGEN & RECYCLE", "Total nitrate produced", round(total_no3_prod, 4), "mg/L"),
    ("NITROGEN & RECYCLE", "Minimum required recycle ratio", round(min_req_r, 4), "ratio"),
    ("NITROGEN & RECYCLE", "Design recycle ratio", round(design_r, 2), "ratio"),
    ("NITROGEN & RECYCLE", "Expected effluent nitrate", round(exp_eff_no3, 4), f"mg/L ({no3_check})"),
    ("NITROGEN & RECYCLE", "Total return flow (RAS and MLR)", round(q_return, 4), "cu.m/hr"),
    ("NITROGEN & RECYCLE", "Total biological through-flow", round(q_bio_through, 4), "cu.m/hr"),
    ("NITROGEN & RECYCLE", "Resulting MBR tank MLSS", round(mbr_mlss, 2), f"mg/L ({mbr_mlss_check})"),
    ("NITROGEN & RECYCLE", "Net nitrate denitrified", round(net_no3_denit, 4), "mg/L"),
    ("TANK VOLUMES", "EQT required volume", round(eqt_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Net nitrate mass removed", round(net_no3_mass_rem, 4), "kg NO3-N/day"),
    ("TANK VOLUMES", "Recycled DO load", round(recycled_do_load, 4), "kg NO3-N/day"),
    ("TANK VOLUMES", "Anoxic tank - Kinetic volume", round(anoxic_kin_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Anoxic tank - Hydraulic minimum", round(anoxic_hyd_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Governing anoxic tank volume", round(gov_anoxic_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Aeration tank - BOD removal volume", round(aer_bod_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Aeration tank - Nitrification volume", round(aer_nit_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Governing total aerobic volume", round(gov_aerobic_vol, 4), "cu.m"),
    ("TANK VOLUMES", "MBR tank required volume", round(mbr_vol, 4), "cu.m"),
    ("SLUDGE & SRT", "Total daily waste sludge", round(total_was_kgd, 4), "kg TSS/day"),
    ("SLUDGE & SRT", "Total reactor biomass inventory", round(total_biomass_kg, 4), "kg MLSS"),
    ("SLUDGE & SRT", "Total system SRT (Sludge Age)", round(total_system_srt, 4), f"days ({total_srt_check})"),
    ("SLUDGE & SRT", "Aerobic SRT (checking)", round(aerobic_srt, 4), f"days ({aer_srt_check})"),
    ("SLUDGE & SRT", "Adjusted aeration tank volume (if SRT < min)", round(adj_aer_vol, 4), "cu.m"),
    ("BLOWERS & MEMBRANES", "Biological oxygen demand (AOR)", round(aor_kgd, 4), "kg O2/day"),
    ("BLOWERS & MEMBRANES", "Standard oxygen transfer (SOR)", round(sor_kgd, 4), "kg O2/day"),
    ("BLOWERS & MEMBRANES", "Fine bubbles aeration airflow", round(fine_bubble_airflow, 4), "Normal cu.m/hr"),
    ("BLOWERS & MEMBRANES", "Required MBR membrane area", round(req_mbr_area, 4), "sq.m"),
    ("BLOWERS & MEMBRANES", "MBR coarse bubble scouring air", round(mbr_scouring_air, 4), "Normal cu.m/hr"),
    ("CHEMICALS & SLUDGE", "Net alkalinity dose needed", round(net_alk_needed, 4), "kg CaCO3/day"),
Use code with caution.
("CHEMICALS & SLUDGE", "Caustic soda (NaOH 100% pure)", round(naoh_pure_kgd, 4), "kg/day"),
("CHEMICALS & SLUDGE", "50% liquid caustic dosing rate", round(naoh_50pct_lhr, 4), "L/hr"),
("CHEMICALS & SLUDGE", "PAC powder dose for phosphate removal", round(pac_powder_kgd, 4), "kg/day"),
("CHEMICALS & SLUDGE", "PAC dosing rate @ 10% batch solution", round(pac_10pct_lhr, 4), "L/hr"),
("CHEMICALS & SLUDGE", "Daily WAS pumping volume", round(daily_was_vol, 4), "cu.m/day"),
("CHEMICALS & SLUDGE", "Aerobic sludge digester volume (option 1)", round(asd_opt1_vol, 4), "cu.m"),
("CHEMICALS & SLUDGE", "Aerobic sludge digester volume (option 2)", round(asd_opt2_vol, 4), "cu.m"),
("CHEMICALS & SLUDGE", "Dewatered wet sludge cake (22% DS)", round(wet_sludge_cake, 4), "kg/day"),
("DISINFECTION & DEFOAMER", "Target chlorine (Cl2) dose", round(target_cl2_dose, 2), "mg/L"),
("DISINFECTION & DEFOAMER", "Pure chlorine (Cl2) required", round(pure_cl2_kgd, 4), "kg Cl2/day"),
("DISINFECTION & DEFOAMER", "12% liquid NaOCl dosing rate", round(naocl_12pct_lhr, 4), "L/hr"),
("DISINFECTION & DEFOAMER", "Chlorine contact/clean water tank (30 mins)", round(cct_vol, 4), "cu.m"),
("DISINFECTION & DEFOAMER", "Target defoamer dose", round(target_defoamer_dose, 2), f"mg/L ({defoamer_note})"),
("DISINFECTION & DEFOAMER", "Neat defoamer required", round(neat_defoamer_kgd, 4), "kg/day"),
("DISINFECTION & DEFOAMER", "Neat liquid defoamer rate", round(neat_defoamer_lhr, 4), "L/hr"),
("DISINFECTION & DEFOAMER", "Defoamer Dosing Pump @ 10% Batch Solution", round(defoamer_10pct_lhr, 4), "L/hr"),
]
df_full_calc = pd.DataFrame(full_calc_rows, columns=["Section", "Parameter", "Calculated Value", "Unit / Status"])
with st.expander("View Full Step-by-Step Calculation Sheet (All Sections & Intermediate Values)", expanded=False):
st.dataframe(df_full_calc, use_container_width=True, hide_index=True)

# ==============================================================================
# 1-CLICK MULTI-TAB EXCEL EXPORT
# ==============================================================================
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
df_res_left.to_excel(writer, sheet_name="Executive_Results", index=False, startrow=0, startcol=0)
df_res_right.to_excel(writer, sheet_name="Executive_Results", index=False, startrow=0, startcol=4)
df_civil.to_excel(writer, sheet_name="Civil_Dimensions", index=False)
df_full_calc.to_excel(writer, sheet_name="Full_StepByStep_Calc", index=False)
st.download_button(
label="Download Complete MBR STP Calculation Workbook (.xlsx)",
data=buffer.getvalue(),
file_name=f"MBR_STP_Complete_Design_{int(inflow)}CMD.xlsx",
mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
