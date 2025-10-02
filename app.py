import io
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from fpdf import FPDF            # fpdf2
from fpdf.enums import XPos, YPos  # for new_x/new_y

# ----------------------------
# Streamlit page setup & styles
# ----------------------------
st.set_page_config(page_title="Compounding Escalator Comparator", page_icon="📈", layout="wide")

st.markdown(
    """
    <style>
      .app-title {font-size: 28px; font-weight: 700; margin-bottom: 0.25rem;}
      .app-sub   {color:#6b7280; margin-bottom: 1rem;}
      .pill {background:#EEF2FF; color:#3730A3; padding:4px 10px; border-radius:999px; font-size:12px; display:inline-block;}
      .smallnote {color:#6b7280; font-size:12px;}
      .st-emotion-cache-13ln4jf {padding-top: 1rem;} /* compact top padding */
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown('<div class="app-title">📈 Annual Compounding Escalator – Side-by-Side</div>', unsafe_allow_html=True)
st.markdown('<div class="app-sub">Enter numbers once, see a 5/10/15/20/25-year T-chart, differences, and a comparison graph. Export to Excel or PDF.</div>', unsafe_allow_html=True)
st.markdown('<span class="pill">Annual Compounding</span>', unsafe_allow_html=True)

# ----------------------------
# Inputs
# ----------------------------
# Separate principals for A and B
col_a, col_b, col_c, col_d, col_e = st.columns([1, 1, 1, 1, 1])

with col_a:
    principal_a = st.number_input("Initial Amount A", min_value=0.0, value=100.0, step=1.0, format="%.2f")
with col_b:
    rate_a = st.number_input("Rate A (%)", min_value=0.0, value=2.99, step=0.01, format="%.2f")
with col_c:
    principal_b = st.number_input("Initial Amount B", min_value=0.0, value=75.0, step=1.0, format="%.2f")
with col_d:
    rate_b = st.number_input("Rate B (%)", min_value=0.0, value=3.50, step=0.01, format="%.2f")
with col_e:
    preset = st.selectbox("Quick Years", [5, 10, 15, 20, 25], index=4)

years = st.number_input("Years (editable)", min_value=1, value=preset, step=1)

st.markdown('<div class="smallnote">Example: A=100 at 2.99% vs B=75 at 3.50% → compare side by side …</div>', unsafe_allow_html=True)

# ----------------------------
# Core calculation
# ----------------------------
@st.cache_data
def build_table(P1: float, r1: float, P2: float, r2: float, n_years: int) -> pd.DataFrame:
    """Return dataframe with Year, Series A, Series B, Difference (B - A). Annual compounding."""
    vals_a, vals_b = [], []
    r1n, r2n = r1 / 100.0, r2 / 100.0
    for y in range(0, n_years + 1):  # include year 0
        va = P1 * ((1 + r1n) ** y)
        vb = P2 * ((1 + r2n) ** y)
        vals_a.append(va)
        vals_b.append(vb)
    df = pd.DataFrame({
        "Year": list(range(0, n_years + 1)),
        f"Value A @ {r1:.2f}% (Start {P1:,.2f})": np.round(vals_a, 2),
        f"Value B @ {r2:.2f}% (Start {P2:,.2f})": np.round(vals_b, 2),
    })
    df["Difference (B - A)"] = np.round(df.iloc[:, 2] - df.iloc[:, 1], 2)
    return df

df = build_table(principal_a, rate_a, principal_b, rate_b, years)

# ----------------------------
# Layout: Table & Chart
# ----------------------------
left, right = st.columns([1.25, 1])

with left:
    st.markdown("### T-Chart (Side-by-Side)")
    st.dataframe(df, width="stretch")  # modern replacement for use_container_width

with right:
    st.markdown("### Comparison Chart")
    fig, ax = plt.subplots()
    ax.plot(df["Year"], df.iloc[:, 1], label=df.columns[1])
    ax.plot(df["Year"], df.iloc[:, 2], label=df.columns[2])
    ax.set_xlabel("Year")
    ax.set_ylabel("Value")
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)

# ----------------------------
# Export helpers
# ----------------------------
def to_excel_bytes(dataframe: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="Escalator")
    buffer.seek(0)
    return buffer.read()

class SimplePDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        # Use enums (fpdf2) instead of deprecated ln=
        self.cell(0, 10, "Compounding Escalator Report",
                  align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

def to_pdf_bytes(dataframe: pd.DataFrame, P1: float, r1: float, P2: float, r2: float, n: int) -> bytes:
    pdf = SimplePDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_font("Helvetica", "", 10)

    # Meta rows
    pdf.cell(0, 7,
             f"Start A: {P1:,.2f} @ {r1:.2f}%   |   Start B: {P2:,.2f} @ {r2:.2f}%   |   Years: {n}",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 7,
             f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    # Table header
    col_w = [18, 58, 58, 46]  # Year, A, B, Diff
    headers = list(dataframe.columns)
    pdf.set_font("Helvetica", "B", 10)
    for w, h in zip(col_w, headers):
        pdf.cell(w, 8, h, border=1, align="C")
    pdf.ln(8)

    # Rows
    pdf.set_font("Helvetica", "", 10)
    for _, row in dataframe.iterrows():
        pdf.cell(col_w[0], 8, str(int(row["Year"])), border=1, align="C")
        pdf.cell(col_w[1], 8, f"{row[headers[1]]:,.2f}", border=1, align="R")
        pdf.cell(col_w[2], 8, f"{row[headers[2]]:,.2f}", border=1, align="R")
        pdf.cell(col_w[3], 8, f"{row['Difference (B - A)']:,.2f}", border=1, align="R")
        pdf.ln(8)

    # Modern fpdf2 returns bytes/bytearray; legacy fpdf returns str
    out = pdf.output()  # no deprecated dest=
    if isinstance(out, bytearray):
        return bytes(out)
    elif isinstance(out, bytes):
        return out
    else:
        return out.encode("latin-1")

# ----------------------------
# Export Buttons
# ----------------------------
st.markdown("### Export")
c1, c2 = st.columns(2)

with c1:
    excel_bytes = to_excel_bytes(df)
    st.download_button(
        "⬇️ Download Excel",
        data=excel_bytes,
        file_name="compounding_escalator.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )

with c2:
    pdf_bytes = to_pdf_bytes(df, principal_a, rate_a, principal_b, rate_b, years)
    st.download_button(
        "⬇️ Download PDF Report",
        data=pdf_bytes,
        file_name="compounding_escalator.pdf",
        mime="application/pdf",
        width="stretch"
    )

# ----------------------------
# Footnote
# ----------------------------
st.markdown(
    """
    <div class="smallnote">
    Notes: Annual compounding. Values rounded to 2 decimals for readability.
    </div>
    """,
    unsafe_allow_html=True,
)
