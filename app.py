import streamlit as st
from config import PAGE_TITLE, PAGE_ICON
from styles import CUSTOM_CSS
from pdf_utils import extract_text
from embeddings import load_model, compute_rankings
from components import (
    render_metric_cards,
    render_results_tabs,
    render_score_chart,
    render_empty_state,
)

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 0.5rem 0;">
        <div style="font-size: 2.5rem;">🎯</div>
        <div style="font-size: 1.3rem; font-weight: 700; background: linear-gradient(135deg, #6366f1, #a78bfa); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">ResumeAnalyst</div>
        <div style="font-size: 0.8rem; color: #64748b; margin-top: 2px;">AI-Powered Resume Screening</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-title">📄 Resume Upload</div>', unsafe_allow_html=True)
    uploaded_resumes = st.file_uploader(
        "Upload PDF resumes",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    st.markdown('<div style="margin-top:1rem"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-section-title">📋 Job Description</div>', unsafe_allow_html=True)

    jd_method = st.radio(
        "Input method",
        ["Paste text", "Upload PDF"],
        horizontal=True,
        label_visibility="collapsed",
    )

    job_description = ""
    if jd_method == "Paste text":
        job_description = st.text_area(
            "Paste the job description",
            height=200,
            placeholder="Paste the full job description here...",
            label_visibility="collapsed",
        )
    else:
        jd_file = st.file_uploader("Upload JD as PDF", type=["pdf"], label_visibility="collapsed")
        if jd_file:
            job_description = extract_text(jd_file) or ""
            if job_description:
                st.success("Job description extracted")
            else:
                st.error("Could not extract text from JD")

    st.markdown('<div style="margin-top:1rem"></div>', unsafe_allow_html=True)
    analyze_btn = st.button("🚀 Analyze Resumes", use_container_width=True)

st.markdown('<div class="hero-title">Resume Screening</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Upload resumes and a job description to find the best candidates using AI-powered semantic matching.</div>', unsafe_allow_html=True)

if analyze_btn:
    if not uploaded_resumes:
        st.error("⚠️ Please upload at least one resume PDF.")
        st.stop()

    if not job_description.strip():
        st.error("⚠️ Please provide a job description.")
        st.stop()

    with st.spinner(""):
        progress = st.progress(0, text="Loading AI model...")
        model = load_model()
        progress.progress(30, text="Extracting text from resumes...")

        resumes = []
        skipped = []
        for i, pdf in enumerate(uploaded_resumes):
            text = extract_text(pdf)
            if text:
                resumes.append({"filename": pdf.name, "text": text})
            else:
                skipped.append(pdf.name)
            pct = 30 + int(40 * (i + 1) / len(uploaded_resumes))
            progress.progress(pct, text=f"Processing {pdf.name}...")

        if skipped:
            st.warning(f"⚠️ Skipped {len(skipped)} file(s) with unreadable content: {', '.join(skipped)}")

        if not resumes:
            progress.empty()
            st.error("❌ No valid resumes to analyze.")
            st.stop()

        progress.progress(75, text="Computing semantic similarity...")
        results = compute_rankings(model, resumes, job_description.strip())
        progress.progress(100, text="Done!")
        progress.empty()

    st.session_state["results"] = results

if "results" in st.session_state:
    results = st.session_state["results"]
    render_metric_cards(results)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    render_results_tabs(results)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    render_score_chart(results)
else:
    render_empty_state()
