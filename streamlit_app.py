import json
import os
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

from analyzer import (
    analyze_infrastructure,
    analyze_infrastructure_repository,
)


st.set_page_config(
    page_title="AI Cloud Infra Explainer & Risk Analyzer",
    page_icon="☁️",
    layout="wide",
)

st.title("☁️ AI Cloud Infrastructure Explainer & Risk Analyzer")
st.write(
    "Use this app to get a quick AI-powered review of your cloud infrastructure-as-code.\n\n"
    "You can analyze a single Terraform/CloudFormation snippet, or upload a ZIP of a whole repo."
)

mode = st.radio(
    "Analysis mode",
    ["Single file / snippet", "Repository (ZIP upload)"],
    horizontal=True,
)

with st.sidebar:
    st.header("Configuration")
    iac_type = st.selectbox(
        "Infrastructure-as-code type",
        ["terraform", "cloudformation", "kubernetes-manifest", "generic-aws"],
        index=0,
    )
    st.caption(
        "No code is stored server-side. Analysis happens in-memory only.\n"
        "Do **not** upload secrets, credentials, or sensitive production configs."
    )

# ---------- Helper for repo ZIP handling ----------


def extract_iac_files_from_zip(uploaded_zip) -> dict:
    """
    Extract IaC files from an uploaded ZIP into a temp dir, then
    return a mapping {relative_path: file_contents}.
    """
    exts = {".tf", ".tfvars", ".yml", ".yaml", ".json"}
    files = {}

    tmp_dir = tempfile.mkdtemp(prefix="iac_repo_")
    zip_path = os.path.join(tmp_dir, "repo.zip")

    # Save uploaded zip to disk
    with open(zip_path, "wb") as f:
        f.write(uploaded_zip.read())

    # Extract
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(tmp_dir)

    root = Path(tmp_dir)
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            suffix = Path(name).suffix.lower()
            if suffix in exts:
                full_path = Path(dirpath) / name
                rel_path = full_path.relative_to(root)
                try:
                    content = full_path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                files[str(rel_path)] = content

    return files


# ---------- Single-file mode ----------

if mode == "Single file / snippet":
    st.subheader("Single file / snippet analysis")

    code_input = st.text_area(
        "Paste your IaC configuration here",
        height=280,
        placeholder="e.g. Terraform, CloudFormation YAML/JSON, Kubernetes manifests...",
    )

    analyze_clicked = st.button("🔍 Analyze Single File", type="primary")

    if analyze_clicked:
        if not code_input.strip():
            st.warning("Please paste some infrastructure-as-code configuration first.")
        else:
            with st.spinner("Analyzing with AI..."):
                try:
                    result = analyze_infrastructure(code_input, iac_type=iac_type)
                except Exception as e:
                    st.error(f"Something went wrong while calling the AI API: {e}")
                    st.stop()

            if "raw_response" in result:
                st.warning("The AI response was not valid JSON. Showing raw output:")
                st.code(result["raw_response"])
            else:
                st.success("Analysis complete.")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### 📝 Summary")
                    st.write(result.get("summary", ""))

                    st.markdown("### ⚠️ Risks & Misconfigurations")
                    for r in result.get("risks", []):
                        st.markdown(f"- {r}")

                    st.markdown("### 💰 Cost Considerations")
                    for c in result.get("cost_considerations", []):
                        st.markdown(f"- {c}")

                with col2:
                    st.markdown("### 🔁 Reliability & Resilience")
                    for r in result.get("reliability_considerations", []):
                        st.markdown(f"- {r}")

                    st.markdown("### ✅ Best Practices & Suggestions")
                    for b in result.get("best_practices", []):
                        st.markdown(f"- {b}")

                    st.markdown("### 📐 AWS Well-Architected View")
                    waa = result.get("well_architected_assessment", {})
                    if isinstance(waa, dict):
                        for key, value in waa.items():
                            pretty = key.replace("_", " ").title()
                            st.markdown(f"**{pretty}:** {value}")

                st.markdown("### 🛠️ Suggested Improved Configuration / Refactor")
                improved = result.get("improved_config", "")
                if improved:
                    st.code(
                        improved,
                        language="hcl" if iac_type == "terraform" else None,
                    )
                else:
                    st.write("No explicit improved configuration provided.")

                st.markdown("### 📦 Raw JSON Output")
                st.code(json.dumps(result, indent=2), language="json")

                st.download_button(
                    "⬇️ Download JSON report",
                    data=json.dumps(result, indent=2),
                    file_name="cloud_infra_single_file_analysis.json",
                    mime="application/json",
                )

# ---------- Repo ZIP mode ----------

else:
    st.subheader("Repository analysis (ZIP upload)")

    st.write(
        "Upload a ZIP file containing your IaC repo (Terraform/CFN/etc.). "
        "The app will scan all `.tf`, `.tfvars`, `.yml`, `.yaml`, `.json` files "
        "and provide an overall assessment plus per-file notes."
    )

    uploaded_zip = st.file_uploader("Upload ZIP of your IaC repository", type=["zip"])

    analyze_repo_clicked = st.button("🔍 Analyze Repository", type="primary")

    if analyze_repo_clicked:
        if uploaded_zip is None:
            st.warning("Please upload a ZIP file first.")
        else:
            with st.spinner("Extracting and analyzing repository with AI..."):
                try:
                    files = extract_iac_files_from_zip(uploaded_zip)
                    if not files:
                        st.warning(
                            "No IaC files found in the ZIP. Expected extensions: "
                            ".tf, .tfvars, .yaml, .yml, .json"
                        )
                        st.stop()

                    result = analyze_infrastructure_repository(files, iac_type=iac_type)
                except Exception as e:
                    st.error(f"Something went wrong while analyzing the repo: {e}")
                    st.stop()

            if "raw_response" in result:
                st.warning("The AI response was not valid JSON. Showing raw output:")
                st.code(result["raw_response"])
            else:
                st.success("Repository analysis complete.")

                st.markdown("### 🌐 Overall Summary")
                st.write(result.get("overall_summary", ""))

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### ⚠️ Overall Risks")
                    for r in result.get("overall_risks", []):
                        st.markdown(f"- {r}")

                    st.markdown("### 💰 Overall Cost Considerations")
                    for c in result.get("overall_cost_considerations", []):
                        st.markdown(f"- {c}")

                with col2:
                    st.markdown("### 🔁 Overall Reliability Considerations")
                    for r in result.get("overall_reliability_considerations", []):
                        st.markdown(f"- {r}")

                    st.markdown("### ✅ Overall Best Practices & Suggestions")
                    for b in result.get("overall_best_practices", []):
                        st.markdown(f"- {b}")

                st.markdown("### 📐 AWS Well-Architected View (Overall)")
                waa = result.get("well_architected_assessment", {})
                if isinstance(waa, dict):
                    for key, value in waa.items():
                        pretty = key.replace("_", " ").title()
                        st.markdown(f"**{pretty}:** {value}")

                per_file = result.get("per_file", [])
                if per_file:
                    st.markdown("### 📄 Per-file breakdown")
                    for file_entry in per_file:
                        st.markdown(f"**{file_entry.get('file_path', '<unknown>')}**")
                        if file_entry.get("summary"):
                            st.write(file_entry["summary"])
                        risks = file_entry.get("risks", [])
                        if risks:
                            st.markdown("- *Risks:*")
                            for r in risks:
                                st.markdown(f"  - {r}")
                        notes = file_entry.get("notes", [])
                        if notes:
                            st.markdown("- *Notes:*")
                            for n in notes:
                                st.markdown(f"  - {n}")
                        st.markdown("---")

                st.markdown("### 📦 Raw JSON Output")
                st.code(json.dumps(result, indent=2), language="json")

                st.download_button(
                    "⬇️ Download repo JSON report",
                    data=json.dumps(result, indent=2),
                    file_name="cloud_infra_repo_analysis.json",
                    mime="application/json",
                )
