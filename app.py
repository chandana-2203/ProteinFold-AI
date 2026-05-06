# app.py

import streamlit as st
from stmol import showmol
import py3Dmol
import requests
import biotite.structure.io as bsio
import os

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title="ProteinFold AI",
    page_icon="🧬",
    layout="wide"
)

# ---------------- CUSTOM CSS ---------------- #
st.markdown("""
<style>
.main {
    background-color: #0f172a;
    color: white;
}

.stButton>button {
    width: 100%;
    border-radius: 12px;
    height: 3em;
    background-color: #2563eb;
    color: white;
    font-size: 16px;
    border: none;
}

.stButton>button:hover {
    background-color: #1d4ed8;
}

.css-1d391kg {
    background-color: #111827;
}

h1, h2, h3 {
    color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ---------------- #
st.sidebar.title("🧬 ProteinFold AI")
st.sidebar.write("Predict protein structures using ESMFold.")

DEFAULT_SEQUENCE = (
    "KVFGRCELAAAMKRHGLDNYRGYSLGNWVCAAKFESNFNTQATNRNTDGSTDYGILQINSR"
    "WWCNDGRTPGSRNLCNIPCSALLSSDITASVNCAKKIVSDGNGMNAWVAWRNRCKGTDVQAWIRGCRL"
)

sequence = st.sidebar.text_area(
    "Enter Protein Sequence",
    DEFAULT_SEQUENCE,
    height=250
)

predict_btn = st.sidebar.button("🔍 Predict Structure")

# ---------------- MOLECULE VIEWER ---------------- #
def visualize_structure(pdb_data):
    viewer = py3Dmol.view(width=900, height=500)

    viewer.addModel(pdb_data, "pdb")
    viewer.setStyle({"cartoon": {"color": "spectrum"}})

    viewer.setBackgroundColor("black")
    viewer.zoomTo()
    viewer.spin(True)

    showmol(viewer, height=500, width=900)

# ---------------- MAIN UI ---------------- #
st.title("🧬 Protein Structure Prediction")
st.write(
    "This application predicts the **3D structure of proteins** using "
    "Meta AI's ESMFold API and visualizes it interactively."
)

# ---------------- PREDICTION FUNCTION ---------------- #
def predict_structure(protein_seq):

    api_url = "https://api.esmatlas.com/foldSequence/v1/pdb/"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    with st.spinner("Predicting protein structure..."):

        response = requests.post(
            api_url,
            headers=headers,
            data=protein_seq
        )

    if response.status_code != 200:
        st.error("❌ Prediction failed. Please try again later.")
        return

    pdb_content = response.content.decode("utf-8")

    # Save PDB file
    pdb_file = "protein_prediction.pdb"

    with open(pdb_file, "w") as file:
        file.write(pdb_content)

    # Load structure for confidence calculation
    structure = bsio.load_structure(
        pdb_file,
        extra_fields=["b_factor"]
    )

    confidence_score = round(structure.b_factor.mean() * 100, 2)

    # ---------------- OUTPUT ---------------- #
    st.success("✅ Protein structure predicted successfully!")

    st.subheader("🧪 3D Protein Visualization")
    visualize_structure(pdb_content)

    st.subheader("📊 Prediction Confidence (pLDDT)")
    st.info(
        f"Average pLDDT Score: **{confidence_score}** / 100"
    )

    st.write("""
    **pLDDT Interpretation**
    - 🟢 90-100 → Very high confidence
    - 🟡 70-89 → Good confidence
    - 🟠 50-69 → Low confidence
    - 🔴 Below 50 → Very low confidence
    """)

    # Download Button
    st.download_button(
        label="⬇ Download PDB File",
        data=pdb_content,
        file_name="predicted_structure.pdb",
        mime="text/plain"
    )

# ---------------- BUTTON ACTION ---------------- #
if predict_btn:

    if len(sequence.strip()) == 0:
        st.warning("⚠ Please enter a protein sequence.")
    else:
        predict_structure(sequence)
