import math
import io
import pandas as pd
import streamlit as st

st.set_page_config(page_title="MBR STP Process & Civil Designer", layout="wide")
st.title("MBR Sewage Treatment Plant (STP) Process & Civil Calculator")
st.caption("Aligned with Metcalf & Eddy Kinetics and DENR DAO 2016-08 / 2021-19 Standards")

# --- SIDEBAR: FILL-UP INPUTS (MATCHING GREEN CELLS) ---
st.sidebar.header("1. Effluent Parameters (mg/L)")
for_reuse = st.sidebar.selectbox("For Water Reuse?", ["Yes", "No"], index=0)
eff_bod = st.sidebar.number_input("Effluent BOD Limit (mg/L)", value=30.0, step=1.0)
eff_cod = st.sidebar.number_input("Effluent COD Limit (mg/L)", value=80.0, step=5.0)
eff_nh3 = st.sidebar.number_input("Effluent Ammonia NH3-N Limit (mg/L)", value=4.0, step=0.5)
eff_no3 = st.sidebar.number_input("Effluent Nitrate NO3-N Limit (mg/L)", value=10.0, step=0.5)
eff_po4 = st.sidebar.number_input("Effluent Reactive Phosphate Limit (mg/L)", value=4.0, step=0.5)
eff_tss = st.sidebar.number_input("Effluent TSS Limit (mg/L)", value=100.0, step=5.0)
eff_og = st.sidebar.number_input("Effluent Oil & Grease Limit (mg/L)", value=5.0, step=1.0)
eff_mbas = st.sidebar.number_input("Effluent Surfactants Limit (mg/L)", value=15.0, step=1.0)

st.sidebar.header("2. Influent Data")
inflow = st.sidebar.number_input("Design Inflow (cu.m/day)", value=236.0, step=10.0)
op_hrs = st.sidebar.number_input("Production Plant Operation (hrs/day)", value=24.0, min_value=1.0, max_value=24.0, step=1.0)
peak_adj = st.sidebar.number_input("Peakflow Adjustment (decimal, e.g. 0.10 = 10%)", value=0.10, step=0.05)

inf_bod = st.sidebar.number_input("Influent BOD (mg/L)", value=300.0, step=10.0)
inf_cod = st.sidebar.number_input("Influent COD (mg/L)", value=500.0, step=10.0)
inf_nh3 = st.sidebar.number_input("Influent TKN / Ammonia NH3-N (mg/L)", value=60.0, step=1.0)
inf_no3 = st.sidebar.number_input("Influent Nitrate NO3-N (mg/L)", value=0.0, step=0.5)
inf_po4 = st.sidebar.number_input("Influent Reactive Phosphate PO4 (mg/L)", value=39.858, step=1.0)
inf_tss = st.sidebar.number_input("Influent TSS (mg/L)", value=300.0, step=10.0)
inf_og = st.sidebar.number_input("Influent Oil & Grease (mg/L)", value=50.0, step=5.0)
inf_mbas = st.sidebar.number_input("Influent Surfactants MBAS (mg/L)", value=30.0, step=1.0)

st.sidebar.header("3. Biological & Operational Criteria")
temp_c = st.sidebar.number_input("Wastewater Temperature (°C)", value=28.0, step=0.5)
design_mlss = st.sidebar.number_input("Design Aeration MLSS (mg/L)", value=6500.0, step=250.0)
eqt_hrt = st.sidebar.number_input("EQT Hydraulic Retention Time (hrs)", value=6.0, step=0.5)
mbr_flux = st.sidebar.number_input("MBR Design Gross Flux (LMH)", value=19.0, step=1.0)
inf_alk = st.sidebar.number_input("Influent Total Alkalinity (mg/L CaCO3)", value=100.0, step=10.0)
recycled_do = st.sidebar.number_input("Recycled DO Concentration (mg/L)", value=3.0, step=0.5)

# --- CORE CALCULATION ENGINE (EXACT EXCEL EQUATIONS) ---
# 1. Design Targets (Linked to Sidebar Effluent Limits)
tgt_bod = eff_bod * 0.20          # e.g., 30 -> 6 mg/L
tgt_cod = eff_cod * 0.50          # e.g., 80 -> 40 mg/L
tgt_nh3 = eff_nh3 * 0.50          # e.g., 4 -> 2 mg/L
tgt_no3 = round(eff_no3 * 0.80, 1) # e.g., 10 -> 8.0 mg/L (Reuse) | 14 -> 11.2 mg/L (DENR Class C)
tgt_po4 = eff_po4 * 0.50          # e.g., 4 -> 2 mg/L
tgt_tss = eff_tss * 0.10          # e.g., 100 -> 10 mg/L
tgt_og  = eff_og * 0.60           # e.g., 5 -> 3 mg/L
tgt_mbas = eff_mbas * 0.80        # e.g., 15 -> 12 mg/L

# 1.1 Flows
q_avg = inflow / op_hrs
q_peak = q_avg * (1.0 + peak_adj)

# 2 & 3. Mass Loads & Ratios
bod_load = (inf_bod * inflow) / 1000.0
bod_removed = ((inf_bod - tgt_bod) * inflow) / 1000.0
cn_ratio = inf_bod / inf_nh3 if inf_nh3 > 0 else 0.0
cod_bod_ratio = inf_cod / inf_bod if inf_bod > 0 else 0.0
cod_status = "Normal Biodegradable" if cod_bod_ratio <= 2.5 else ("Moderately Biodegradable" if cod_bod_ratio <= 3.5 else "High Refractory COD (Add Post-MBR GAC)")

# 4. Biological Kinetics
vol_frac = 0.85 if (inf_tss == 0 or (inf_bod / inf_tss) >= 2.0) else (0.80 if (inf_bod / inf_tss) >= 0.8 else 0.72)
mlvss_kgl = (design_mlss * vol_frac) / 1000.0
y_obs = 0.65 / (1.0 + (0.045 * 15.0 * (1.04 ** (temp_c - 20.0))))
bio_vss_kgd = bod_removed * y_obs
bio_tss_kgd = bio_vss_kgd / vol_frac

snr = 0.0174 * (1.072 ** (temp_c - 28.0))
vol_snr = snr * mlvss_kgl
sdnr = 0.0717231633538879 * (1.04 ** (temp_c - 28.0))
vol_sdnr = sdnr * mlvss_kgl

# Nitrogen & Recycle Balance
n_cell = (bio_vss_kgd * 0.018) / (inflow / 1000.0)
no3_prod = max(0.0, inf_nh3 + inf_no3 - n_cell - tgt_nh3)
min_r = max(0.0, (no3_prod / tgt_no3) - 1.0)
design_r = max(3.0, math.ceil(min_r * 10.0) / 10.0)
exp_no3 = no3_prod / (1.0 + design_r)
no3_status = "Safe" if exp_no3 <= tgt_no3 else "Warning: Increase R"

q_return = q_avg * design_r
q_bio_total = q_avg + q_return
mbr_mlss = design_mlss * ((1.0 + design_r) / design_r)
mbr_mlss_status = "Safe" if mbr_mlss <= 10000.0 else "Warning: >10,000 mg/L"
net_no3_denit = no3_prod - exp_no3

# External Carbon Dosing (3.1)
no3_mass_rem = (net_no3_denit * inflow) / 1000.0
recycled_do_load = (q_return * 24.0 * recycled_do * 0.35) / 1000.0
anoxic_bod_needed = (no3_mass_rem + recycled_do_load) * 4.5
supp_bod_req = max(0.0, anoxic_bod_needed - (bod_removed * 0.65))
carbon_molasses_lhr = (supp_bod_req / 0.75 / 1.38) / 24.0
carbon_acetic_lhr = (supp_bod_req / 0.85 / 1.07) / 24.0
cn_status = "Carbon dosing is required" if supp_bod_req > 0 else "No external carbon dosing needed"

# Tank Volumes
eqt_vol = q_peak * eqt_hrt
anoxic_kin_vol = (no3_mass_rem + recycled_do_load) / vol_sdnr
anoxic_hyd_vol = q_bio_total * 1.0
anoxic_vol = max(anoxic_kin_vol, anoxic_hyd_vol)

aer_bod_vol = bod_removed / (0.493 * mlvss_kgl)
aer_nit_vol = ((no3_prod * inflow) / 1000.0) / vol_snr
aer_vol_base = max(aer_bod_vol, aer_nit_vol)

mbr_vol = inflow * 0.10  # 2.4 hrs nominal HRT

# Waste Sludge & SRT
pac_dose_kgd = ((inf_po4 - tgt_po4) * (inflow / 1000.0)) * 1.79 * 1.5
tss_load = (inf_tss * inflow) / 1000.0
ext_carbon_tss = (supp_bod_req * 0.35) / vol_frac
total_was_kgd = bio_tss_kgd + (tss_load * 0.30) + (pac_dose_kgd * 0.35) + ext_carbon_tss

min_srt_aer_vol = ((8.5 * total_was_kgd) - (mbr_vol * (mbr_mlss / 1000.0))) / (design_mlss / 1000.0)
aer_vol = max(aer_vol_base, min_srt_aer_vol)

total_biomass_kg = ((anoxic_vol + aer_vol) * (design_mlss / 1000.0)) + (mbr_vol * (mbr_mlss / 1000.0))
aerobic_biomass_kg = (aer_vol * (design_mlss / 1000.0)) + (mbr_vol * (mbr_mlss / 1000.0))
total_srt = total_biomass_kg / total_was_kgd
aerobic_srt = aerobic_biomass_kg / total_was_kgd
srt_status = "Pass" if total_srt >= 10.0 else "Failed"
aer_srt_status = "Pass" if aerobic_srt >= 8.0 else "Failed"

# Blowers, Membranes, Chemicals & Sludge
aor_kgd = (1.1 * bod_removed) + (4.57 * ((no3_prod * inflow) / 1000.0)) - (2.86 * no3_mass_rem)
alpha_eff = 0.38 if inf_mbas > 10.0 else 0.45
sor_kgd = aor_kgd / alpha_eff
fine_air_nm3hr = sor_kgd / (24.0 * 0.28 * 0.25)

mbr_area_sqm = ((q_peak * 1000.0) / mbr_flux) * 1.15
scour_air_nm3hr = mbr_area_sqm * 0.25

alk_deficit_kgd = max(0.0, (((no3_prod * 7.14) - (net_no3_denit * 3.57) + 60.0) - inf_alk) * (inflow / 1000.0))
naoh_pure_kgd = alk_deficit_kgd * 0.80
naoh_50_lhr = (naoh_pure_kgd / 0.50 / 1.52) / 24.0
pac_10_lhr = (pac_dose_kgd / 0.10 / 1.05) / 24.0

was_vol_m3d = total_was_kgd / (mbr_mlss / 1000.0)
asd_opt1_vol = was_vol_m3d * 12.0
asd_opt2_vol = (total_was_kgd / 20.0) * 15.0
wet_cake_kgd = (total_was_kgd * 0.72) / 0.22

cl2_dose = 3.0 if for_reuse == "Yes" else 2.0
cl2_kgd = (inflow * cl2_dose) / 1000.0
naocl_12_lhr = ((cl2_kgd / 0.12) / 1.20) / 24.0
cct_vol = q_avg * 0.50

defoamer_dose = 3.0 if inf_mbas > 10.0 else 0.0
defoamer_kgd = (inflow * defoamer_dose) / 1000.0
defoamer_neat_lhr = defoamer_kgd / 24.0
defoamer_10_lhr = (defoamer_kgd / 0.10) / 24.0

# --- DISPLAY EXECUTIVE RESULTS ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Recycle Ratio (R)", f"{design_r:.1f}", f"{exp_no3:.2f} mg/L NO3 ({no3_status})")
col2.metric("Total System SRT", f"{total_srt:.2f} days", f"Aerobic: {aerobic_srt:.2f}d ({srt_status})")
col3.metric("MBR Membrane Area", f"{mbr_area_sqm:,.2f} m²", f"MBR MLSS: {mbr_mlss:,.0f} mg/L")
col4.metric("Total Blower Airflow", f"{fine_air_nm3hr + scour_air_nm3hr:,.1f} Nm³/hr", f"Fine: {fine_air_nm3hr:.1f} | Scour: {scour_air_nm3hr:.1f}")

st.subheader("Process & Equipment Summary")
summary_data = [
    ("EQT Required Volume", f"{eqt_vol:.2f}", "cu.m"),
    ("Governing Anoxic Tank Volume", f"{anoxic_vol:.2f}", "cu.m"),
    ("Governing Total Aerobic Volume", f"{aer_vol:.2f}", "cu.m"),
    ("MBR Tank Required Volume", f"{mbr_vol:.2f}", "cu.m"),
    ("Aerobic Sludge Digester (Opt. 1 - Continuous)", f"{asd_opt1_vol:.2f}", "cu.m"),
    ("Aerobic Sludge Digester (Opt. 2 - Batch Decant)", f"{asd_opt2_vol:.2f}", "cu.m"),
    ("Chlorine Contact / Clean Water Tank (30 min)", f"{cct_vol:.2f}", "cu.m"),
    ("50% Liquid Caustic Soda Dosing Rate", f"{naoh_50_lhr:.2f}", "L/hr"),
    ("PAC Powder Dose / 10% Batch Dosing Rate", f"{pac_dose_kgd:.2f} kg/d | {pac_10_lhr:.2f}", "L/hr"),
    ("12% Liquid NaOCl Disinfection Dosing Rate", f"{naocl_12_lhr:.2f}", "L/hr"),
    ("Silicone-Free Defoamer (10% Batch Solution)", f"{defoamer_10_lhr:.3f}", "L/hr"),
    ("External Carbon Pump (Molasses / 80% Acetic Acid)", f"{carbon_molasses_lhr:.2f} / {carbon_acetic_lhr:.2f}", "L/hr"),
    ("Daily WAS Pumping / Dewatered Cake (22% DS)", f"{was_vol_m3d:.2f} m³/d | {wet_cake_kgd:.2f}", "kg/day"),
]
df_summary = pd.DataFrame(summary_data, columns=["Design Parameter", "Calculated Value", "Unit"])
st.dataframe(df_summary, use_container_width=True, hide_index=True)

# --- CIVIL TANK DIMENSIONS TABLE ---
st.subheader("Civil Tank Dimensions (L × W × H)")
tanks = [
    ("Equalization Tank (EQT)", eqt_vol, 1, 3.5, 1.5, 0.5),
    ("Anoxic Tank", anoxic_vol, 1, 4.0, 1.2, 0.5),
    ("Aeration Tank", aer_vol, 1, 4.5, 2.0, 0.5),
    ("MBR Membrane Tank", mbr_vol, 1, 3.5, 1.5, 0.5),
    ("Aerobic Sludge Digester (Opt. 1)", asd_opt1_vol, 1, 4.0, 1.5, 0.5),
    ("Aerobic Sludge Digester (Opt. 2)", asd_opt2_vol, 1, 4.0, 1.5, 0.5),
   ("Chlorine Contact / Clean Water Tank", cct_vol, 1, 2.5, 4.0, 0.5),
]
civil_rows = []
for name, vol, trains, hw, lw, fb in tanks:
    w_exact = math.sqrt(((vol / trains) / hw) / lw)
    l_exact = w_exact * lw
    w_round = math.ceil(w_exact * 10.0) / 10.0
    l_round = math.ceil(l_exact * 10.0) / 10.0
    h_tot = hw + fb
    vol_prov = trains * w_round * l_round * hw
    civil_rows.append([name, round(vol, 2), trains, hw, lw, round(w_exact, 2), round(l_exact, 2), w_round, l_round, fb, h_tot, round(vol_prov, 2)])

df_civil = pd.DataFrame(civil_rows, columns=[
    "Tank Unit", "Req. Vol (m³)", "Trains", "Water Depth (m)", "L:W Ratio",
    "Exact W (m)", "Exact L (m)", "Rounded W (m)", "Rounded L (m)", "Freeboard (m)", "Wall Ht (m)", "Provided Vol (m³)"
])
st.dataframe(df_civil, use_container_width=True, hide_index=True)

# --- 1-CLICK EXCEL EXPORT ---
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df_summary.to_excel(writer, sheet_name="Process_Summary", index=False)
    df_civil.to_excel(writer, sheet_name="Civil_Dimensions", index=False)

st.download_button(
    label="Download Design Summary & Civil Dimensions (.xlsx)",
    data=buffer.getvalue(),
    file_name=f"MBR_STP_Design_{int(inflow)}CMD.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
