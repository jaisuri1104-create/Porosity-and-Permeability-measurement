
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from scipy import stats

st.set_page_config(page_title="Core Analysis Lab | Porosity & Permeability", page_icon="🪨", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
.main {background: #f5f7fa;}
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
.hero {padding: 1.25rem 1.5rem; border-radius: 16px; color: white;
       background: linear-gradient(115deg,#102a43,#176b87); margin-bottom: 1rem;}
.hero h1 {margin:0; font-size:2rem;}
.hero p {margin:.35rem 0 0 0; opacity:.9;}
.metric-card {background:white; border:1px solid #e5eaf0; border-radius:12px;
              padding: .9rem 1rem; min-height:105px;}
.metric-label {color:#52616b; font-size:.85rem;}
.metric-value {color:#102a43; font-size:1.65rem; font-weight:700;}
.note {background:#edf6fb; border-left:4px solid #168aad; padding:.8rem 1rem; border-radius:6px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>POROSITY & PERMEABILITY MEASUREMENT</h1>
<p>Interactive core-analysis laboratory simulator · Applied Petroleum Engineering</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Laboratory controls")
    st.caption("Choose a test module and enter measured core/laboratory data.")
    module = st.radio("Experiment", ["Porosity measurement", "Permeability measurement", "Combined analysis"])
    st.divider()
    st.markdown("**Units used**")
    st.caption("Length: cm · Volume: cm³ · Flow: cm³/s · Pressure: atm · Viscosity: cP · Permeability: mD")

def metric(label, value, suffix=""):
    st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}{suffix}</div></div>', unsafe_allow_html=True)

def classify_porosity(phi):
    if phi < 5: return "Low"
    if phi < 10: return "Moderate"
    if phi < 15: return "Good"
    return "Excellent"

def porosity_section():
    st.subheader("Module 1 · Core sample porosity")
    st.write("Estimate bulk volume from cylindrical core dimensions, then calculate pore fraction.")
    c1, c2, c3, c4 = st.columns(4)
    with c1: d = st.number_input("Core diameter (cm)", min_value=0.01, value=3.80, step=0.1)
    with c2: length = st.number_input("Core length (cm)", min_value=0.01, value=5.00, step=0.1)
    with c3: vp = st.number_input("Pore volume (cm³)", min_value=0.0, value=12.0, step=0.5)
    with c4: vg_input = st.number_input("Measured grain volume (cm³)", min_value=0.0, value=44.7, step=0.5)

    vb = np.pi * (d**2 / 4) * length
    vg_calc = vb - vp
    phi_total = (vp / vb) * 100 if vb > 0 else np.nan
    st.markdown("**Effective porosity input**")
    vp_eff = st.number_input("Connected/effective pore volume (cm³)", min_value=0.0, value=min(float(vp), 10.0), step=0.5,
                             help="Use connected pore volume measured by a suitable laboratory method. It must not exceed total pore volume.")
    valid = vp <= vb and vp_eff <= vp
    if not valid:
        st.error("Check volumes: pore volume must be ≤ bulk volume, and effective pore volume must be ≤ total pore volume.")
    phi_eff = (vp_eff / vb) * 100 if vb > 0 else np.nan
    phi_class = classify_porosity(phi_total) if valid else "Invalid input"

    a,b,c,dcol = st.columns(4)
    with a: metric("Bulk volume", f"{vb:.2f}", " cm³")
    with b: metric("Calculated grain volume", f"{vg_calc:.2f}", " cm³")
    with c: metric("Total porosity", f"{phi_total:.2f}" if valid else "—", "%")
    with dcol: metric("Effective porosity", f"{phi_eff:.2f}" if valid else "—", "%")

    if valid:
        st.success(f"Porosity classification: **{phi_class}**")
        if not np.isclose(vg_input, vg_calc, rtol=0.03, atol=0.1):
            st.warning(f"Entered grain volume ({vg_input:.2f} cm³) differs from bulk volume − pore volume ({vg_calc:.2f} cm³). Check measurement consistency.")
        else:
            st.info("Measured grain volume is consistent with bulk volume − pore volume.")

        left, right = st.columns([1,1])
        with left:
            st.markdown("**Core volume composition**")
            fig = go.Figure(data=[go.Pie(labels=["Pore space", "Solid grains"], values=[vp, max(vg_calc,0)],
                                         hole=.48, textinfo="label+percent")])
            fig.update_layout(height=330, margin=dict(t=20,b=20,l=10,r=10), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("**Conceptual pore/grain cross-section**")
            rng = np.random.default_rng(7)
            n = 320
            # Pore dots approximately represent the entered total porosity.
            pore_n = int(np.clip(phi_total,0,100)/100*n)
            pts = rng.uniform(0,1,(n,2))
            fig2, ax = plt.subplots(figsize=(5,3.2))
            ax.scatter(pts[pore_n:,0], pts[pore_n:,1], s=25, c="#b8a27a", marker="s", label="Solid grains")
            ax.scatter(pts[:pore_n,0], pts[:pore_n,1], s=25, c="#168aad", marker="o", label="Pore space")
            ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f"Conceptual texture · {phi_total:.1f}% pore fraction")
            ax.legend(loc="upper center", bbox_to_anchor=(.5,-.08), ncol=2, frameon=False)
            for spine in ax.spines.values(): spine.set_visible(False)
            st.pyplot(fig2, use_container_width=True)
        with st.expander("Equations and interpretation"):
            st.latex(r"V_b = \\pi \\left(\\frac{D^2}{4}\\right)L")
            st.latex(r"V_g = V_b - V_p")
            st.latex(r"\\phi_t = \\frac{V_p}{V_b}\\times 100")
            st.latex(r"\\phi_e = \\frac{V_{p,connected}}{V_b}\\times 100")
            st.caption("The simulator treats effective pore volume as connected pore volume. Total porosity includes all pore space; effective porosity excludes isolated or ineffective pores.")
    return {"bulk_volume_cm3":vb, "grain_volume_cm3":vg_calc, "pore_volume_cm3":vp,
            "total_porosity_pct":phi_total, "effective_porosity_pct":phi_eff, "classification":phi_class}

def permeability_section():
    st.subheader("Module 2 · Permeability by steady-state Darcy flow")
    st.write("For a single-phase fluid flowing through a cylindrical core under steady, laminar conditions:")
    st.latex(r"k = \\frac{Q\\,\\mu\\,L}{A\\,\\Delta P}")
    st.caption("With Q in cm³/s, μ in cP, L in cm, A in cm² and ΔP in atm, the numerical result is Darcy; multiply by 1000 for mD.")
    x1,x2,x3 = st.columns(3)
    with x1: diameter = st.number_input("Core diameter (cm)", min_value=0.01, value=3.80, step=0.1, key="pd")
    with x2: length = st.number_input("Core length (cm)", min_value=0.01, value=5.00, step=0.1, key="pl")
    with x3: q = st.number_input("Flow rate (cm³/s)", min_value=0.000001, value=0.50, format="%.4f")
    y1,y2,y3 = st.columns(3)
    with y1: mu = st.number_input("Fluid viscosity (cP)", min_value=0.000001, value=1.00, step=0.1)
    with y2: dp = st.number_input("Pressure drop ΔP (atm)", min_value=0.000001, value=0.25, step=0.05)
    with y3: npoints = st.slider("Number of flow-rate points for plot", 5, 25, 11)
    area = np.pi * diameter**2 / 4
    k_d = q * mu * length / (area * dp)
    k_md = k_d * 1000
    p1,p2,p3 = st.columns(3)
    with p1: metric("Cross-sectional area", f"{area:.3f}", " cm²")
    with p2: metric("Permeability", f"{k_md:.2f}", " mD")
    with p3: metric("Permeability", f"{k_d:.5f}", " D")

    st.markdown("**Darcy-law response**")
    q_values = np.linspace(max(q*.1, 1e-6), q*2, npoints)
    dp_values = q_values * mu * length / (area * k_d)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=q_values, y=dp_values, mode="lines+markers", name="Darcy prediction"))
    fig.add_trace(go.Scatter(x=[q], y=[dp], mode="markers", marker=dict(size=12), name="Entered test point"))
    fig.update_layout(xaxis_title="Flow rate (cm³/s)", yaxis_title="Pressure drop (atm)",
                      height=360, margin=dict(t=20,b=20,l=20,r=20))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Sensitivity to pressure drop at constant flow rate**")
    dp_range = np.linspace(dp*.5, dp*2, 20)
    k_range = q*mu*length/(area*dp_range)*1000
    fig2 = go.Figure(go.Scatter(x=dp_range, y=k_range, mode="lines+markers"))
    fig2.update_layout(xaxis_title="Pressure drop (atm)", yaxis_title="Calculated permeability (mD)",
                       height=300, margin=dict(t=20,b=20,l=20,r=20))
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("Assumptions and laboratory notes"):
        st.markdown("""
        - Single-phase, incompressible fluid (or an appropriately corrected equivalent flow rate).
        - Steady-state, laminar flow; no significant leaks or bypass around the core.
        - Core is fully saturated and fluid viscosity is known at test temperature.
        - Pressure drop is measured across the core, excluding tubing/end effects where possible.
        - For gas permeability, gas slippage (Klinkenberg) and gas compressibility corrections may be required; this basic module does not apply them.
        """)
    return {"area_cm2":area, "flow_rate_cm3_s":q, "viscosity_cp":mu,
            "pressure_drop_atm":dp, "permeability_darcy":k_d, "permeability_md":k_md}

# ---------- Main ----------
por_data = None
perm_data = None
if module in ["Porosity measurement", "Combined analysis"]:
    por_data = porosity_section()
if module in ["Permeability measurement", "Combined analysis"]:
    st.divider()
    perm_data = permeability_section()

if module == "Combined analysis":
    st.divider()
    st.subheader("Combined core-analysis summary")
    summary = {}
    if por_data: summary.update(por_data)
    if perm_data: summary.update(perm_data)
    st.dataframe(pd.DataFrame([summary]).T.rename(columns={0:"Result"}), use_container_width=True)
    st.download_button("Download results as CSV", pd.DataFrame([summary]).to_csv(index=False),
                       file_name="core_analysis_results.csv", mime="text/csv")

st.divider()
st.markdown("""
<div class="note">
<b>Educational use:</b> This is a laboratory teaching simulator, not a certified core-analysis instrument.
Use measured laboratory data and the applicable laboratory standard for real reservoir characterization.
</div>
""", unsafe_allow_html=True)
st.caption("Core Analysis Lab · Porosity & Permeability · Python / Streamlit")
