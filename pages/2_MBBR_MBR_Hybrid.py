import math
import io
import json
import pandas as pd
import streamlit as st

st.title("MBBR-MBR Hybrid Sewage Treatment Plant (STP) Calculator")
st.caption("EQT → Anoxic IFAS → MBBR → MBR | Synced with Master MBBR-MBR Excel Workbook (Metcalf & Eddy Kinetics)")

# ==============================================================================
# SIDEBAR: PROJECT SAVE AS / OPEN (.JSON)
# ==============================================================================
st.sidebar.header("Project File (Save As / Open)")
uploaded_preset = st.sidebar.file_uploader("Open Saved Project (.json)", type=["json"])
preset = json.load(uploaded_preset) if uploaded_preset is not None else {}

proj_name = st.sidebar.text_input("Project Name", value=preset.get("proj_name", "ATI_MBBR_MBR_20MLD"))

# ==============================================================================
# SIDEBAR: FILL-UP THE GREEN CELLS (SYNCED WITH EXCEL DATA VALIDATION LIMITS)
# ==============================================================================
st.sidebar.header("1. Effluent Parameters (mg/L)")
reuse_default = 1 if preset.get("for_reuse", "No") == "Yes" else 0
for_reuse = st.sidebar.selectbox("For reuse?", ["No", "Yes"], index=reuse_default)

with st.sidebar.expander("Client Effluent Limits (Column D)", expanded=False):
    eff_bod = st.number_input("Effluent BOD Limit (mg/L)", value=float(preset.get("eff_bod", 30.0)), min_value=0.0, step=1.0)
    eff_cod = st.number_input("Effluent COD Limit (mg/L)", value=float(preset.get("eff_cod", 60.0)), min_value=0.0, step=5.0)
    eff_nh3 = st.number_input("Effluent Ammonia (NH3-N) Limit (mg/L)", value=float(preset.get("eff_nh3", 3.0)), min_value=0.0, step=0.5)
    eff_no3 = st.number_input("Effluent Nitrate (NO3-N) Limit (mg/L)", value=float(preset.get("eff_no3", 20.0)), min_value=0.0, step=0.5)
    eff_po4 = st.number_input("Effluent Reactive Phosphate Limit (mg/L)", value=float(preset.get("eff_po4", 2.0)), min_value=0.0, step=0.5)
    eff_tss = st.number_input("Effluent TSS Limit (mg/L)", value=float(preset.get("eff_tss", 100.0)), min_value=0.0, step=5.0)
    eff_og = st.number_input("Effluent Oil and grease Limit (mg/L)", value=float(preset.get("eff_og", 5.0)), min_value=0.0, step=1.0)
    eff_mbas = st.number_input("Effluent Surfactants Limit (mg/L)", value=float(preset.get("eff_mbas", 3.0)), min_value=0.0, step=1.0)

with st.sidebar.expander("Design Effluent Targets (Column E)", expanded=True):
    tgt_bod = st.number_input("Design BOD target (mg/L)", value=float(preset.get("tgt_bod", 27.0)), min_value=0.0, step=1.0)
    tgt_cod = st.number_input("Design COD target (mg/L)", value=float(preset.get("tgt_cod", 54.0)), min_value=0.0, step=5.0)
    tgt_nh3 = st.number_input("Design Ammonia (NH3-N) target (mg/L)", value=float(preset.get("tgt_nh3", 3.0)), min_value=0.0, step=0.5)
    tgt_no3 = st.number_input("Design Nitrate (NO3-N) target (mg/L)", value=float(preset.get("tgt_no3", 18.0)), min_value=0.0, step=0.5)
    tgt_po4 = st.number_input("Design Reactive Phosphate target (mg/L)", value=float(preset.get("tgt_po4", 2.0)), min_value=0.0, step=0.5)
    tgt_tss = st.number_input("Design TSS target (mg/L)", value=float(preset.get("tgt_tss", 90.0)), min_value=0.0, step=1.0)
    tgt_og = st.number_input("Design Oil and grease target (mg/L)", value=float(preset.get("tgt_og", 5.0)), min_value=0.0, step=0.5)
    tgt_mbas = st.number_input("Design Surfactants target (mg/L)", value=float(preset.get("tgt_mbas", 3.0)), min_value=0.0, step=1.0)

limit_checks = [
    ("BOD", tgt_bod, eff_bod),
    ("COD", tgt_cod, eff_cod),
    ("NH3-N", tgt_nh3, eff_nh3),
    ("NO3-N", tgt_no3, eff_no3),
    ("PO4", tgt_po4, eff_po4),
    ("TSS", tgt_tss, eff_tss),
    ("Oil & Grease", tgt_og, eff_og),
    ("Surfactants", tgt_mbas, eff_mbas),
]
for label, tgt_val, eff_val in limit_checks:
    if tgt_val > eff_val:
        st.sidebar.warning(f"{label} target ({tgt_val:g} mg/L) exceeds client limit ({eff_val:g} mg/L).")

st.sidebar.header("2. Influent Data")
inflow = st.sidebar.number_input(
    "Inflow (cu.m/day)",
    value=min(200000.0, max(10.0, float(preset.get("inflow", 20000.0)))),
    min_value=10.0,
    max_value=200000.0,
    step=100.0,
)
op_hrs_default = 0 if float(preset.get("op_hrs", 24.0)) == 16.0 else 1
op_hrs = float(st.sidebar.selectbox(
    "Production plant operation (hrs/day)",
    options=[16, 24],
    index=op_hrs_default,
))
peak_adj = st.sidebar.number_input(
    "Peakflow adjustment (decimal) [0.00–1.50]",
    value=min(1.50, max(0.0, float(preset.get("peak_adj", 0.10)))),
    min_value=0.0,
    max_value=1.50,
    step=0.05,
)

inf_bod = st.sidebar.number_input("Influent BOD (mg/L)", value=float(preset.get("inf_bod", 287.5)), min_value=0.0, max_value=10000.0, step=10.0)
inf_cod = st.sidebar.number_input("Influent COD (mg/L)", value=float(preset.get("inf_cod", 220.0)), min_value=0.0, max_value=10000.0, step=10.0)
inf_nh3 = st.sidebar.number_input("Influent Ammonia (NH3-N) / TKN (mg/L)", value=float(preset.get("inf_nh3", 63.5)), min_value=0.0, max_value=10000.0, step=1.0)
inf_no3 = st.sidebar.number_input("Influent Nitrate (NO3-N) (mg/L)", value=float(preset.get("inf_no3", 22.0)), min_value=0.0, max_value=10000.0, step=0.5)
inf_po4 = st.sidebar.number_input("Influent Reactive Phosphate (mg/L)", value=float(preset.get("inf_po4", 17.0)), min_value=0.0, max_value=10000.0, step=1.0)
inf_tss = st.sidebar.number_input("Influent TSS (mg/L)", value=float(preset.get("inf_tss", 100.0)), min_value=0.0, max_value=10000.0, step=10.0)
inf_og = st.sidebar.number_input("Influent Oil and grease (mg/L)", value=float(preset.get("inf_og", 57.5)), min_value=0.0, max_value=10000.0, step=5.0)
inf_mbas = st.sidebar.number_input("Influent Surfactants (mg/L)", value=float(preset.get("inf_mbas", 3.5)), min_value=0.0, max_value=10000.0, step=1.0)

st.sidebar.header("3. Biological & MBBR Design Criteria")
temp_c = st.sidebar.number_input(
    "Wastewater temperature (°C) [15.0–30.0]",
    value=min(30.0, max(15.0, float(preset.get("temp_c", 28.0)))),
    min_value=15.0,
    max_value=30.0,
    step=0.5,
)
design_mlss = st.sidebar.number_input(
    "Design suspended MLSS (MBR) (mg/L) [2,500–4,500]",
    value=min(4500.0, max(2500.0, float(preset.get("design_mlss", 3500.0)))),
    min_value=2500.0,
    max_value=4500.0,
    step=250.0,
)

cn_preview = inf_bod / inf_nh3 if inf_nh3 > 0 else 0.0
if inf_bod < 200.0 and cn_preview < 3.5:
    st.sidebar.warning("Low-BOD / High-N: Set Suspended MLSS to 3,000–3,500 mg/L (Biofilm carries nitrifiers).")
elif inf_bod > 500.0:
    st.sidebar.info("High-BOD: Keep Suspended MLSS at 4,000–4,500 mg/L (Prevents screen clogging).")
else:
    st.sidebar.success("Normal Strength: 3,500–4,500 mg/L Suspended MLSS Optimal.")

media_default = 0 if float(preset.get("media_choice", 500.0)) == 500.0 else 1
media_choice = st.sidebar.selectbox(
    "MBBR Carrier Media Type (SSA)",
    options=[500.0, 800.0],
    format_func=lambda x: f"{int(x)} sq.m/cu.m — {'K1/K3 Cylinder Media' if x == 500 else 'High-Surface Chip Media'}",
    index=media_default,
)
mbbr_fill = st.sidebar.slider(
    "MBBR Target Carrier Fill Fraction [0.30–0.67]",
    min_value=0.30,
    max_value=0.67,
    value=min(0.67, max(0.30, float(preset.get("mbbr_fill", 0.50)))),
    step=0.05,
)
anox_ifas_default = 0 if preset.get("anoxic_carriers", "Yes") == "Yes" else 1
anoxic_carriers = st.sidebar.selectbox("Anoxic IFAS (HDPE Carriers in Anoxic Tank)", ["Yes", "No"], index=anox_ifas_default)
anoxic_fill = (
    st.sidebar.slider(
        "Anoxic Target Carrier Fill Fraction [0.40–0.60]",
        min_value=0.40,
        max_value=0.60,
        value=min(0.60, max(0.40, float(preset.get("anoxic_fill", 0.50)))),
        step=0.05,
    )
    if anoxic_carriers == "Yes"
    else 0.0
)
base_salr_bod = st.sidebar.number_input("Design SALR - BOD @ 28°C (g BOD/sq.m·d)", value=float(preset.get("base_salr_bod", 7.5)), min_value=1.0, step=0.5)
base_salr_nh3 = st.sidebar.number_input("Design SALR - Nitrification @ 28°C (g NH3-N/sq.m·d)", value=float(preset.get("base_salr_nh3", 1.0)), min_value=0.2, step=0.1)

st.sidebar.header("4. Others")
eqt_hrt = st.sidebar.number_input(
    "EQT Hydraulic retention time (hrs) [1.5–8.0]",
    value=min(8.0, max(1.5, float(preset.get("eqt_hrt", 4.0)))),
    min_value=1.5,
    max_value=8.0,
    step=0.5,
)
mbr_flux = st.sidebar.number_input(
    "MBR design flux input (LMH) [12.0–25.0]",
    value=min(25.0, max(12.0, float(preset.get("mbr_flux", 19.0)))),
    min_value=12.0,
    max_value=25.0,
    step=1.0,
)
inf_alk = st.sidebar.number_input(
    "Influent alkalinity input (mg/L CaCO3) [0–500]",
    value=min(500.0, max(0.0, float(preset.get("inf_alk", 100.0)))),
    min_value=0.0,
    max_value=500.0,
    step=10.0,
)
recycled_do = st.sidebar.number_input(
    "Recycled DO concentration (mg/L) [0.5–6.0]",
    value=min(6.0, max(0.5, float(preset.get("recycled_do", 3.0)))),
    min_value=0.5,
    max_value=6.0,
    step=0.5,
)
was_hrs = st.sidebar.number_input(
    "WAS pumping window (hrs/day) [0.5–24.0]",
    value=min(24.0, max(0.5, float(preset.get("was_hrs", 2.0)))),
    min_value=0.5,
    max_value=24.0,
    step=0.5,
)

with st.sidebar.expander("Pump TDH (10m Default) & Flow Mode", expanded=False):
    tdh_eqt = st.number_input("EQT Lift Pump TDH (m) [8.0–25.0]", value=min(25.0, max(8.0, float(preset.get("tdh_eqt", 10.0)))), min_value=8.0, max_value=25.0, step=0.5)
    tdh_anox = st.number_input("Anoxic to Aeration TDH (m, if pumped) [3.0–20.0]", value=min(20.0, max(3.0, float(preset.get("tdh_anox", 4.0)))), min_value=3.0, max_value=20.0, step=0.5)
    tdh_aer = st.number_input("Aeration to MBR TDH (m, if pumped) [3.0–20.0]", value=min(20.0, max(3.0, float(preset.get("tdh_aer", 4.0)))), min_value=3.0, max_value=20.0, step=0.5)
    tdh_mbr = st.number_input("MBR to CCT TDH (m, if pumped) [3.0–20.0]", value=min(20.0, max(3.0, float(preset.get("tdh_mbr", 6.5)))), min_value=3.0, max_value=20.0, step=0.5)
    tdh_ras = st.number_input("RAS/MLR Return Pump TDH (m) [8.0–25.0]", value=min(25.0, max(8.0, float(preset.get("tdh_ras", 10.0)))), min_value=8.0, max_value=25.0, step=0.5)
    tdh_was = st.number_input("WAS Pump TDH (m) [8.0–25.0]", value=min(25.0, max(8.0, float(preset.get("tdh_was", 10.0)))), min_value=8.0, max_value=25.0, step=0.5)
    mode_eqt = st.selectbox("EQT to Anoxic tank", ["pump", "gravity"], index=0 if preset.get("mode_eqt", "pump") == "pump" else 1)
    mode_anox = st.selectbox("Anoxic tank to Aeration tank", ["gravity", "pump"], index=0 if preset.get("mode_anox", "gravity") == "gravity" else 1)
    mode_aer = st.selectbox("Aeration tank to MBR", ["gravity", "pump"], index=0 if preset.get("mode_aer", "gravity") == "gravity" else 1)
    mode_mbr = st.selectbox("MBR to CCT", ["gravity", "pump"], index=0 if preset.get("mode_mbr", "gravity") == "gravity" else 1)
    mode_ras = st.selectbox("RAS/MLR return loop to Anoxic tank", ["pump", "gravity"], index=0 if preset.get("mode_ras", "pump") == "pump" else 1)
    mode_was = st.selectbox("WAS to ASD", ["pump", "gravity"], index=0 if preset.get("mode_was", "pump") == "pump" else 1)

# Save As (.json) button in sidebar
current_preset = {
    "proj_name": proj_name,
    "for_reuse": for_reuse,
    "eff_bod": eff_bod, "eff_cod": eff_cod, "eff_nh3": eff_nh3, "eff_no3": eff_no3,
    "eff_po4": eff_po4, "eff_tss": eff_tss, "eff_og": eff_og, "eff_mbas": eff_mbas,
    "tgt_bod": tgt_bod, "tgt_cod": tgt_cod, "tgt_nh3": tgt_nh3, "tgt_no3": tgt_no3,
    "tgt_po4": tgt_po4, "tgt_tss": tgt_tss, "tgt_og": tgt_og, "tgt_mbas": tgt_mbas,
    "inflow": inflow, "op_hrs": op_hrs, "peak_adj": peak_adj,
    "inf_bod": inf_bod, "inf_cod": inf_cod, "inf_nh3": inf_nh3, "inf_no3": inf_no3,
    "inf_po4": inf_po4, "inf_tss": inf_tss, "inf_og": inf_og, "inf_mbas": inf_mbas,
    "temp_c": temp_c, "design_mlss": design_mlss,
    "media_choice": media_choice, "mbbr_fill": mbbr_fill,
    "anoxic_carriers": anoxic_carriers, "anoxic_fill": anoxic_fill,
    "base_salr_bod": base_salr_bod, "base_salr_nh3": base_salr_nh3,
    "eqt_hrt": eqt_hrt, "mbr_flux": mbr_flux, "inf_alk": inf_alk,
    "recycled_do": recycled_do, "was_hrs": was_hrs,
    "tdh_eqt": tdh_eqt, "tdh_anox": tdh_anox, "tdh_mbbr": tdh_mbbr,
    "tdh_mbr": tdh_mbr, "tdh_ras": tdh_ras, "tdh_was": tdh_was,
    "mode_eqt": mode_eqt, "mode_anox": mode_anox, "mode_mbbr": mode_mbbr,
    "mode_mbr": mode_mbr, "mode_ras": mode_ras, "mode_was": mode_was,
}
safe_proj_filename = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in proj_name.strip()) or "MBBR_MBR_Project"
st.sidebar.download_button(
    label="Save As Project Preset (.json)",
    data=json.dumps(current_preset, indent=2),
    file_name=f"{safe_proj_filename}.json",
    mime="application/json",
)

# ==============================================================================
# CALCULATION ENGINE (0.80-BUFFERED TRUE IFAS HYBRID KINETICS)
# ==============================================================================
q_avg = inflow / op_hrs
q_peak = q_avg * (1.0 + peak_adj)

load_bod = (inf_bod * inflow) / 1000.0
load_cod = (inf_cod * inflow) / 1000.0
load_nh3 = (inf_nh3 * inflow) / 1000.0
load_no3 = (inf_no3 * inflow) / 1000.0
load_po4 = (inf_po4 * inflow) / 1000.0
load_tss = (inf_tss * inflow) / 1000.0
load_og = (inf_og * inflow) / 1000.0
load_mbas = (inf_mbas * inflow) / 1000.0

bod_removed = max(0.0, ((inf_bod - tgt_bod) * inflow) / 1000.0)
cn_ratio = inf_bod / inf_nh3 if inf_nh3 > 0 else 0.0
cod_bod_ratio = inf_cod / inf_bod if inf_bod > 0 else 0.0
cod_bod_check = (
    "normal biodegradable" if cod_bod_ratio <= 2.5
    else ("moderately biodegradable" if cod_bod_ratio <= 3.5 else "high refractory COD: add post-MBR GAC filter")
)

vol_frac = 0.85 if (inf_tss == 0 or (inf_bod / inf_tss) >= 2.0) else (0.80 if (inf_bod / inf_tss) >= 0.8 else 0.72)
mlvss_kgm3 = (design_mlss * vol_frac) / 1000.0
y_obs = 0.65 / (1.0 + (0.045 * 15.0 * (1.04 ** (temp_c - 20.0))))
bio_vss_kgd = bod_removed * y_obs
bio_tss_kgd = bio_vss_kgd / vol_frac

snr = 0.0174 * (1.072 ** (temp_c - 28.0))
vol_snr = snr * mlvss_kgm3

n_cell_growth = (bio_vss_kgd * 0.018) / (inflow / 1000.0) if inflow > 0 else 0.0
nh3_oxidized = max(0.0, inf_nh3 - n_cell_growth - tgt_nh3)
total_no3_prod = max(0.0, nh3_oxidized + inf_no3)
min_req_r = max(0.0, (total_no3_prod / tgt_no3) - 1.0) if tgt_no3 > 0 else 0.0
design_r = max(3.0, math.ceil(min_req_r * 10.0) / 10.0)
exp_eff_no3 = total_no3_prod / (1.0 + design_r)
no3_check = "Safe" if exp_eff_no3 <= tgt_no3 else "Warning: increase the recycle ratio"

q_return = q_avg * design_r
q_bio_through = q_avg + q_return
mbr_mlss = design_mlss * ((1.0 + design_r) / design_r)
mbr_mlss_check = "Safe" if mbr_mlss <= 10000.0 else "Warning: > 10,000 mg/L"
net_no3_denit = total_no3_prod - exp_eff_no3

net_no3_mass_rem = (net_no3_denit * inflow) / 1000.0
recycled_do_load = (q_return * 24.0 * recycled_do * 0.35) / 1000.0
anoxic_bod_needed = (net_no3_mass_rem + recycled_do_load) * 4.5
supp_bod_req = max(0.0, anoxic_bod_needed - (bod_removed * 0.65))

base_sdnr = 0.105 if supp_bod_req > 0 else 0.0717231633538879
sdnr = base_sdnr * (1.04 ** (temp_c - 28.0))
vol_sdnr = sdnr * mlvss_kgm3

carbon_pump_opt1 = (supp_bod_req / 0.75 / 1.38) / 24.0
carbon_pump_opt2 = (supp_bod_req / 0.85 / 1.07) / 24.0
cn_check = "carbon dosing is required" if supp_bod_req > 0 else "no external carbon dosing needed"

eqt_vol = q_peak * eqt_hrt
adj_salr_denit = (1.0 if supp_bod_req > 0 else 0.65) * (1.04 ** (temp_c - 28.0))
if anoxic_carriers == "Yes":
    anoxic_biofilm_rate = (adj_salr_denit * media_choice * anoxic_fill) / 1000.0
    anoxic_kin_vol = (net_no3_mass_rem + recycled_do_load) / (anoxic_biofilm_rate + (0.80 * vol_sdnr))
else:
    anoxic_biofilm_rate = 0.0
    anoxic_kin_vol = (net_no3_mass_rem + recycled_do_load) / vol_sdnr
anoxic_hyd_vol = q_avg * 2.0
gov_anoxic_vol = max(anoxic_kin_vol, anoxic_hyd_vol)

# MBBR / IFAS Reactor Sizing (Biofilm SALR + 0.80-Buffered Suspended MLSS)
adj_salr_bod = base_salr_bod * (1.04 ** (temp_c - 28.0))
adj_salr_nh3 = base_salr_nh3 * (1.072 ** (temp_c - 28.0))
mbbr_bod_area = (bod_removed * 1000.0) / adj_salr_bod
mbbr_nit_area = (nh3_oxidized * inflow) / adj_salr_nh3

mbbr_bod_vol = (bod_removed * 1000.0) / ((adj_salr_bod * media_choice * mbbr_fill) + (0.80 * 1.20 * mlvss_kgm3 * 1000.0))
mbbr_nit_vol = (nh3_oxidized * inflow) / ((adj_salr_nh3 * media_choice * mbbr_fill) + (0.80 * vol_snr * 1000.0))
gov_mbbr_vol = max(mbbr_bod_vol, mbbr_nit_vol)

req_mbbr_media = gov_mbbr_vol * mbbr_fill
req_anoxic_media = (gov_anoxic_vol * anoxic_fill) if anoxic_carriers == "Yes" else 0.0
req_media_vol = req_mbbr_media + req_anoxic_media
retention_screen_area = (q_bio_through / 35.0) * (2.0 if anoxic_carriers == "Yes" else 1.0)

if inflow < 1000.0:
    hybrid_verdict = "Note: Pure MBR likely more economical (<1,000 CMD)"
elif mbbr_nit_area > mbbr_bod_area:
    hybrid_verdict = "Optimal for Hybrid MBBR-MBR (Nitrification-governed concrete savings)"
else:
    hybrid_verdict = "Consider 2-Stage MBBR or Pure MBR (BOD-governed)"

mbr_vol = inflow * 0.10

pac_powder_kgd = max(0.0, (inf_po4 - tgt_po4) * (inflow / 1000.0)) * 1.79 * 1.5
pac_10pct_lhr = (pac_powder_kgd / 0.10 / 1.05) / 24.0

net_alk_needed = max(
    0.0,
    (((nh3_oxidized * 7.14) - (net_no3_denit * 3.57) + 60.0) - inf_alk) * (inflow / 1000.0),
)
naoh_pure_kgd = net_alk_needed * 0.80
naoh_50pct_lhr = (naoh_pure_kgd / 0.50 / 1.52) / 24.0

ext_carbon_tss = (supp_bod_req * 0.35) / vol_frac
total_was_kgd = bio_tss_kgd + (load_tss * 0.30) + (pac_powder_kgd * 0.35) + ext_carbon_tss

total_biomass_kg = ((gov_anoxic_vol + gov_mbbr_vol) * (design_mlss / 1000.0)) + (mbr_vol * (mbr_mlss / 1000.0))
aerobic_biomass_kg = (gov_mbbr_vol * (design_mlss / 1000.0)) + (mbr_vol * (mbr_mlss / 1000.0))
total_system_srt = (total_biomass_kg / total_was_kgd) if total_was_kgd > 0 else 0.0
aerobic_srt = (aerobic_biomass_kg / total_was_kgd) if total_was_kgd > 0 else 0.0

total_srt_check = (
    "Pass (Hybrid Biofilm Active)" if 4.0 <= total_system_srt <= 15.0
    else ("Failed: Low Suspended SRT (<4d)" if total_system_srt < 4.0 else "High Suspended SRT (>15d): Lower Suspended MLSS")
)
aer_srt_check = (
    "Pass" if 3.0 <= aerobic_srt <= 12.0
    else ("Low Aerobic Suspended SRT (<3d)" if aerobic_srt < 3.0 else "High Aerobic Suspended SRT (>12d)")
)
# MBBR Medium/Coarse-Bubble Grid Oxygen & Floor Mixing Check
aor_kgd = max(
    0.0,
    (1.1 * bod_removed)
    + (4.57 * ((nh3_oxidized * inflow) / 1000.0))
    - (2.86 * net_no3_mass_rem),
)
alpha_factor = 0.45 if inf_mbas > 10.0 else 0.55
sor_kgd = aor_kgd / alpha_factor
mbbr_sote_airflow = sor_kgd / (24.0 * 0.28 * 0.16)
mbbr_rolling_floor = (gov_mbbr_vol / 4.5) * 7.0
mbbr_airflow = max(mbbr_sote_airflow, mbbr_rolling_floor)

req_mbr_area = ((q_peak * 1000.0) / mbr_flux) * 1.15
mbr_scouring_air = req_mbr_area * 0.25

daily_was_vol = total_was_kgd / (mbr_mlss / 1000.0)
asd_opt1_vol = daily_was_vol * 12.0
asd_opt2_vol = (total_was_kgd / 20.0) * 15.0
wet_sludge_cake = (total_was_kgd * 0.72) / 0.22

target_cl2_dose = 3.0 if for_reuse == "Yes" else 2.0
pure_cl2_kgd = (inflow * target_cl2_dose) / 1000.0
naocl_12pct_lhr = ((pure_cl2_kgd / 0.12) / 1.20) / 24.0
cct_vol = q_avg * 0.50

target_defoamer_dose = 3.0 if inf_mbas > 10.0 else 0.0
neat_defoamer_kgd = (inflow * target_defoamer_dose) / 1000.0
neat_defoamer_lhr = neat_defoamer_kgd / 24.0
defoamer_10pct_lhr = (neat_defoamer_kgd / 0.10) / 24.0
defoamer_note = "Silicone-Free / Polyalkylene Glycol (PAG) or Fatty-Alcohol Defoamer Only"

# ==============================================================================
# DISPLAY: EXECUTIVE RESULTS DASHBOARD
# ==============================================================================
st.markdown(
    """
    <style>
    [data-testid="stMetricValue"] { font-size: 1.55rem !important; }
    [data-testid="stMetricDelta"] { font-size: 0.78rem !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.subheader(f"RESULTS — Executive Summary ({proj_name})")
st.info(
    f"**Technology Fit Check:** {hybrid_verdict} | **Min. Retention Screen Area:** {retention_screen_area:.2f} sq.m (≤ 35 m/hr) | "
    f"**MLR/RAS Recycle Ratio:** {design_r:.1f} ({q_return:,.2f} cu.m/hr)"
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Governing MBBR Volume", f"{gov_mbbr_vol:,.2f} cu.m", f"HDPE Media ({int(media_choice)}): {req_media_vol:,.2f} cu.m")
m2.metric("Total Suspended SRT", f"{total_system_srt:.2f} days", f"Aerobic: {aerobic_srt:.2f}d | {total_srt_check}")
m3.metric("Required MBR Membrane Area", f"{req_mbr_area:,.2f} sq.m", f"MBR MLSS: {mbr_mlss:,.2f} mg/L ({mbr_mlss_check})")
m4.metric("Total Blower Airflow", f"{mbbr_airflow + mbr_scouring_air:,.2f} Nm³/hr", f"MBBR: {mbbr_airflow:.2f} | Scour: {mbr_scouring_air:.2f}")

c_left, c_right = st.columns(2)

with c_left:
    st.markdown("**Tank Sizes, Media & Dosing System**")
    results_left = [
        ("EQT required volume", round(eqt_vol, 2), "cu.m"),
        (f"Governing Anoxic tank volume ({'IFAS' if anoxic_carriers == 'Yes' else 'Suspended'})", round(gov_anoxic_vol, 2), "cu.m"),
        ("Governing total MBBR volume", round(gov_mbbr_vol, 2), "cu.m"),
        ("Required HDPE carrier media volume (Total)", round(req_media_vol, 2), "cu.m"),
        ("Min. MBBR media retention screen area", round(retention_screen_area, 2), "sq.m"),
        ("MBR tank required volume", round(mbr_vol, 2), "cu.m"),
        ("ASD volume (Continuous / Non-Decant)", round(asd_opt1_vol, 2), "cu.m"),
        ("ASD volume (Batch-Decant Thickened)", round(asd_opt2_vol, 2), "cu.m"),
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
        ("Total system SRT (Suspended)", round(total_system_srt, 2), f"days ({total_srt_check})"),
        ("Aerobic SRT (checking)", round(aerobic_srt, 2), f"days ({aer_srt_check})"),
        ("Total suspended biomass inventory", round(total_biomass_kg, 2), "kg MLSS"),
        ("Biological oxygen demand (AOR)", round(aor_kgd, 2), "kg O2/day"),
        ("Standard oxygen transfer (SOR)", round(sor_kgd, 2), "kg O2/day"),
        ("MBBR medium-bubble aeration airflow", round(mbbr_airflow, 2), "Normal cu.m/hr"),
        ("Required MBR membrane area", round(req_mbr_area, 2), "sq.m"),
        ("MBR coarse bubble scouring air", round(mbr_scouring_air, 2), "Normal cu.m/hr"),
        ("Daily WAS pumping volume", round(daily_was_vol, 2), "cu.m/day"),
        ("Dewatered wet sludge cake (22% DS)", round(wet_sludge_cake, 2), "kg/day"),
    ]
    df_res_right = pd.DataFrame(results_right, columns=["Parameter", "Value", "Unit"])
    st.dataframe(df_res_right, use_container_width=True, hide_index=True)

# ==============================================================================
# CIVIL TANK DIMENSIONS TABLE
# ==============================================================================
st.subheader("Tank Dimensions (Civil Sizing)")
tank_specs = [
    ("Equalization tank (EQT)", eqt_vol, 1, 3.5, 1.5, 0.5),
    ("Anoxic Tank", gov_anoxic_vol, 1, 4.0, 1.2, 0.5),
    ("MBBR", gov_mbbr_vol, 1, 4.5, 2.0, 0.5),
    ("MBR membrane tank", mbr_vol, 1, 3.5, 1.5, 0.5),
    ("ASD (Continuous / Non-Decant)", asd_opt1_vol, 1, 4.0, 1.5, 0.5),
    ("ASD (Batch-Decant Thickened)", asd_opt2_vol, 1, 4.0, 1.5, 0.5),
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
# SUBMERSIBLE PUMP SCHEDULE (PUMP / GRAVITY TOGGLE + 1 COMMON STANDBY)
# ==============================================================================
st.subheader("Submersible Pump Schedule")

def duty_count(flow_m3hr):
    if flow_m3hr <= 200.0:
        return 1
    if flow_m3hr <= 400.0:
        return 2
    if flow_m3hr <= 800.0:
        return 3
    if flow_m3hr <= 1500.0:
        return 4
    if flow_m3hr <= 2000.0:
        return 5
    if flow_m3hr <= 3000.0:
        return 6
    return 7

pump_inputs = [
    ("EQT to Anoxic tank", mode_eqt, q_peak, tdh_eqt),
    ("Anoxic tank to MBBR", mode_anox, q_bio_through, tdh_anox),
    ("MBBR to MBR", mode_mbbr, q_bio_through, tdh_mbbr),
    ("MBR to CCT", mode_mbr, q_peak, tdh_mbr),
    ("RAS/MLR return loop to Anoxic tank", mode_ras, q_return, tdh_ras),
    ("WAS to ASD", mode_was, daily_was_vol / was_hrs, tdh_was),
]
pump_rows = []
for svc, flow_type, tot_q, tdh in pump_inputs:
    if flow_type == "pump" and tot_q > 0.0:
        duty = duty_count(tot_q)
        standby = 1
        installed = duty + standby
        q_each = tot_q / duty
        ls_each = q_each / 3.6
        shaft_kw = ((q_each / 3600.0) * 9.81 * tdh) / 0.60
        motor_kw = max(0.75, math.ceil(shaft_kw * 1.20 * 10.0) / 10.0)
        note = f"{duty}duty+{standby}standby"
    else:
        tot_q = 0.0
        tdh = 0.0
        duty = 0
        standby = 0
        installed = 0
        q_each = 0.0
        ls_each = 0.0
        shaft_kw = 0.0
        motor_kw = 0.0
        note = "Gravity transfer"
    pump_rows.append([
        svc, flow_type, round(tot_q, 2), duty, standby, installed,
        round(q_each, 2), round(ls_each, 2), round(tdh, 1),
        round(shaft_kw, 2), round(motor_kw, 1), note
    ])

df_pumps = pd.DataFrame(pump_rows, columns=[
    "Submersible pump service", "Type of flow", "Total design flow, cu.m/hr",
    "Duty pumps, QTY", "Standby pumps, QTY", "Total installed, QTY",
    "Flow per pump, cu.m/hr", "Flow per pump, L/S", "Estimated design TDH, m",
    "Hydraulic + shaft kW/pump", "Recommended motor, kW", "Arrangement notes"
])
st.dataframe(df_pumps, use_container_width=True, hide_index=True)

# ==============================================================================
# AIR BLOWER SCHEDULE (3-SYSTEM HEADER + 1 COMMON STANDBY, kPa)
# ==============================================================================
st.subheader("Air Blower Schedule")

def blower_duty_count(airflow_nm3hr):
    if airflow_nm3hr <= 1500.0:
        return 1
    if airflow_nm3hr <= 3000.0:
        return 2
    if airflow_nm3hr <= 5000.0:
        return 3
    return 4

blower_inputs = [
    ("MBBR medium/coarse bubble blower", mbbr_airflow, 4.5, 4.0),
    ("MBR coarse scouring blower", mbr_scouring_air, 3.5, 4.0),
    ("EQT+ASD coarse mixing blower", (eqt_vol + asd_opt1_vol) * 1.5, 4.0, 4.0),
]
blower_rows = []
for svc, tot_air, depth_m, loss_kpa in blower_inputs:
    duty = blower_duty_count(tot_air) if tot_air > 0.0 else 0
    standby = 1 if tot_air > 0.0 else 0
    installed = duty + standby
    air_each = tot_air / duty if duty > 0 else 0.0
    press_kpa = (depth_m * 9.81) + loss_kpa
    shaft_kw = ((air_each / 3600.0) * press_kpa) / 0.65
    motor_kw = math.ceil(shaft_kw * 1.20) if shaft_kw > 0.0 else 0
    blower_rows.append([
        svc, round(tot_air, 2), duty, standby, installed,
        round(air_each, 2), round(depth_m, 1), round(loss_kpa, 1),
        round(press_kpa, 3), round(shaft_kw, 2), motor_kw
    ])

df_blowers = pd.DataFrame(blower_rows, columns=[
    "Blower system service", "Total design airflow (N cu.m/hr)",
    "Duty blowers (QTY)", "Standby blowers (QTY)", "Total installed (QTY)",
    "Airflow per blower (N cu.m/hr)", "Governing water depth (m)",
    "Diffuser + pipe loss (kPa)", "Discharge pressure (kPa)",
    "Shaft power/blower (kW)", "Recommended motor (kW)"
])
st.dataframe(df_blowers, use_container_width=True, hide_index=True)
# ==============================================================================
# FULL STEP-BY-STEP CALCULATION SHEET & MULTI-TAB EXCEL EXPORT
# ==============================================================================
full_calc_rows = [
    ("PROJECT INFO", "Project Name", proj_name, "identifier"),
    ("1.1 INFLUENT", "Average inflow", round(q_avg, 4), "cu.m/hr"),
    ("1.1 INFLUENT", "Peak inflow", round(q_peak, 4), "cu.m/hr"),
    ("2. POLLUTANT MASS LOAD", "BOD Daily mass load", round(load_bod, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "COD Daily mass load", round(load_cod, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Ammonia (NH3-N) Daily mass load", round(load_nh3, 4), "kg/day"),
    ("2. POLLUTANT MASS LOAD", "Nitrate (NO3-N) Daily mass load", round(load_no3, 4), "kg/day"),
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
    ("NITROGEN & RECYCLE", "Ammonia oxidized in MBBR", round(nh3_oxidized, 4), "mg/L"),
    ("NITROGEN & RECYCLE", "Total nitrate produced (incl. influent NO3-N)", round(total_no3_prod, 4), "mg/L"),
    ("NITROGEN & RECYCLE", "Minimum required recycle ratio", round(min_req_r, 4), "ratio"),
    ("NITROGEN & RECYCLE", "Design recycle ratio", round(design_r, 2), "ratio"),
    ("NITROGEN & RECYCLE", "Expected effluent nitrate", round(exp_eff_no3, 4), f"mg/L ({no3_check})"),
    ("NITROGEN & RECYCLE", "Total return flow (RAS and MLR)", round(q_return, 4), "cu.m/hr"),
    ("NITROGEN & RECYCLE", "Total biological through-flow", round(q_bio_through, 4), "cu.m/hr"),
    ("NITROGEN & RECYCLE", "Resulting MBR tank MLSS", round(mbr_mlss, 2), f"mg/L ({mbr_mlss_check})"),
    ("NITROGEN & RECYCLE", "Net nitrate denitrified", round(net_no3_denit, 4), "mg/L"),
    ("TANK VOLUMES", "EQT required volume", round(eqt_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Temp.-adjusted SALR - Denitrification", round(adj_salr_denit, 4), "g NO3-N/sq.m.day"),
    ("TANK VOLUMES", "Net nitrate mass removed", round(net_no3_mass_rem, 4), "kg NO3-N/day"),
    ("TANK VOLUMES", "Recycled DO load", round(recycled_do_load, 4), "kg NO3-N/day"),
    ("TANK VOLUMES", "Anoxic tank - Kinetic volume", round(anoxic_kin_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Anoxic tank - Hydraulic minimum", round(anoxic_hyd_vol, 4), "cu.m"),
    ("TANK VOLUMES", "Governing anoxic tank volume", round(gov_anoxic_vol, 4), "cu.m"),
    ("MBBR DESIGN", "Media specific surface area (SSA)", round(media_choice, 1), "sq.m/cu.m"),
    ("MBBR DESIGN", "Target carrier fill fraction (MBBR)", round(mbbr_fill, 2), "ratio"),
    ("MBBR DESIGN", "Target carrier fill fraction (Anoxic IFAS)", round(anoxic_fill, 2), "ratio"),
    ("MBBR DESIGN", "Temp.-adjusted SALR - BOD", round(adj_salr_bod, 4), "g BOD/sq.m.day"),
    ("MBBR DESIGN", "Temp.-adjusted SALR - Nitrification", round(adj_salr_nh3, 4), "g NH3-N/sq.m.day"),
    ("MBBR DESIGN", "MBBR - BOD carrier area", round(mbbr_bod_area, 2), "sq.m"),
    ("MBBR DESIGN", "MBBR - Nitrification carrier area", round(mbbr_nit_area, 2), "sq.m"),
    ("MBBR DESIGN", "Governing total MBBR volume", round(gov_mbbr_vol, 4), "cu.m"),
    ("MBBR DESIGN", "Required HDPE carrier media (MBBR)", round(req_mbbr_media, 4), "cu.m"),
    ("MBBR DESIGN", "Required HDPE carrier media (Anoxic IFAS)", round(req_anoxic_media, 4), "cu.m"),
    ("MBBR DESIGN", "Required HDPE carrier media (Total)", round(req_media_vol, 4), "cu.m"),
    ("MBBR DESIGN", "Min. MBBR media retention screen area", round(retention_screen_area, 4), "sq.m"),
    ("MBR & SLUDGE", "MBR tank required volume", round(mbr_vol, 4), "cu.m"),
    ("MBR & SLUDGE", "Total daily waste sludge", round(total_was_kgd, 4), "kg TSS/day"),
    ("MBR & SLUDGE", "Total suspended biomass inventory", round(total_biomass_kg, 4), "kg MLSS"),
    ("MBR & SLUDGE", "Total system SRT (Suspended)", round(total_system_srt, 4), f"days ({total_srt_check})"),
    ("MBR & SLUDGE", "Aerobic SRT (checking)", round(aerobic_srt, 4), f"days ({aer_srt_check})"),
    ("BLOWERS & MEMBRANES", "Biological oxygen demand (AOR)", round(aor_kgd, 4), "kg O2/day"),
    ("BLOWERS & MEMBRANES", "Standard oxygen transfer (SOR)", round(sor_kgd, 4), "kg O2/day"),
    ("BLOWERS & MEMBRANES", "MBBR aeration airflow (SOTE)", round(mbbr_sote_airflow, 4), "Normal cu.m/hr"),
    ("BLOWERS & MEMBRANES", "Minimum carrier rolling floor check", round(mbbr_rolling_floor, 4), "Normal cu.m/hr"),
    ("BLOWERS & MEMBRANES", "Governing MBBR aeration airflow", round(mbbr_airflow, 4), "Normal cu.m/hr"),
    ("BLOWERS & MEMBRANES", "Required MBR membrane area", round(req_mbr_area, 4), "sq.m"),
    ("BLOWERS & MEMBRANES", "MBR coarse bubble scouring air", round(mbr_scouring_air, 4), "Normal cu.m/hr"),
    ("CHEMICALS & SLUDGE", "Net alkalinity dose needed", round(net_alk_needed, 4), "kg CaCO3/day"),
    ("CHEMICALS & SLUDGE", "Caustic soda (NaOH 100% pure)", round(naoh_pure_kgd, 4), "kg/day"),
    ("CHEMICALS & SLUDGE", "50% liquid caustic dosing rate", round(naoh_50pct_lhr, 4), "L/hr"),
    ("CHEMICALS & SLUDGE", "PAC powder dose for phosphate removal", round(pac_powder_kgd, 4), "kg/day"),
    ("CHEMICALS & SLUDGE", "PAC dosing rate @ 10% batch solution", round(pac_10pct_lhr, 4), "L/hr"),
    ("CHEMICALS & SLUDGE", "Daily WAS pumping volume", round(daily_was_vol, 4), "cu.m/day"),
    ("CHEMICALS & SLUDGE", "ASD volume (Continuous / Non-Decant)", round(asd_opt1_vol, 4), "cu.m"),
    ("CHEMICALS & SLUDGE", "ASD volume (Batch-Decant Thickened)", round(asd_opt2_vol, 4), "cu.m"),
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

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df_res_left.to_excel(writer, sheet_name="Executive_Results", index=False, startrow=0, startcol=0)
    df_res_right.to_excel(writer, sheet_name="Executive_Results", index=False, startrow=0, startcol=4)
    df_civil.to_excel(writer, sheet_name="Civil_Dimensions", index=False)
    df_pumps.to_excel(writer, sheet_name="Submersible_Pumps", index=False)
    df_blowers.to_excel(writer, sheet_name="Air_Blowers", index=False)
    df_full_calc.to_excel(writer, sheet_name="Full_StepByStep_Calc", index=False)

st.download_button(
    label=f"Download {proj_name} MBBR-MBR Workbook (.xlsx)",
    data=buffer.getvalue(),
    file_name=f"{safe_proj_filename}_MBBR_MBR_{int(inflow)}CMD.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
