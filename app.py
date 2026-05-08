import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import time

from utils.extractor import extract_text
from utils.preprocessor import preprocess
from utils.skills_extractor import extract_skills, get_missing_skills
from utils.ats_scorer import calculate_ats_score, get_score_label
from utils.classifier import classify_role
from utils.gemini_client import (
    get_resume_feedback,
    get_improved_bullets,
    generate_interview_questions,
    generate_cover_letter,
)

st.set_page_config(
    page_title="AI Resume Analyzer & ATS Predictor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


def render_gauge(score: float, label: str, color: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": f"ATS Score — {label}", "font": {"size": 20}},
        delta={"reference": 60, "increasing": {"color": "green"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "darkblue"},
            "bar": {"color": color},
            "bgcolor": "white",
            "borderwidth": 2,
            "bordercolor": "gray",
            "steps": [
                {"range": [0, 40], "color": "#ffcccc"},
                {"range": [40, 60], "color": "#ffe5b4"},
                {"range": [60, 80], "color": "#cce5ff"},
                {"range": [80, 100], "color": "#ccffcc"},
            ],
            "threshold": {
                "line": {"color": "red", "width": 4},
                "thickness": 0.75,
                "value": 60,
            },
        },
    ))
    fig.update_layout(height=280, margin=dict(t=40, b=10, l=10, r=10))
    return fig


def render_skills_chart(resume_skills, missing_skills):
    categories = ["Found in Resume", "Missing from Resume"]
    values = [len(resume_skills), len(missing_skills)]
    colors = ["#4CAF50", "#F44336"]
    fig = go.Figure(go.Bar(
        x=categories, y=values,
        marker_color=colors,
        text=values, textposition="outside",
    ))
    fig.update_layout(
        title="Skills Overview",
        yaxis_title="Count",
        height=320,
        margin=dict(t=40, b=10, l=10, r=10),
    )
    return fig


def render_role_chart(scores: dict):
    df = pd.DataFrame(list(scores.items()), columns=["Role", "Match %"])
    df = df.sort_values("Match %", ascending=True)
    fig = px.bar(df, x="Match %", y="Role", orientation="h",
                 color="Match %", color_continuous_scale="Blues",
                 text="Match %")
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(
        title="Role Match Analysis",
        height=320,
        margin=dict(t=40, b=10, l=10, r=10),
        showlegend=False,
    )
    return fig


def sidebar():
    st.sidebar.title("📄 Resume Analyzer")
    st.sidebar.markdown("---")
    st.sidebar.markdown("### How to use")
    st.sidebar.markdown("""
1. Upload your resume (PDF or DOCX)
2. Paste the job description
3. Click **Analyze Resume**
4. Explore your results across tabs
    """)
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Features")
    st.sidebar.markdown("""
- ✅ ATS Score Prediction
- ✅ Skill Extraction & Gap Analysis
- ✅ Role Classification
- ✅ AI Resume Feedback
- ✅ Improved Bullet Points
- ✅ Interview Question Generator
- ✅ Cover Letter Generator
    """)
    st.sidebar.markdown("---")
    st.sidebar.info("Powered by Google Gemini AI + TF-IDF")


def main():
    sidebar()

    st.title("🤖 AI Resume Analyzer & ATS Score Predictor")
    st.markdown("Upload your resume and job description to get a full AI-powered analysis.")
    st.markdown("---")

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.subheader("📤 Upload Resume")
        uploaded_file = st.file_uploader(
            "Upload your resume", type=["pdf", "docx"],
            help="Supported formats: PDF, DOCX"
        )

    with col2:
        st.subheader("📋 Job Description")
        job_description = st.text_area(
            "Paste the job description here",
            height=200,
            placeholder="Paste the full job description you are applying for...",
        )

    st.markdown("---")

    if st.button("🔍 Analyze Resume", type="primary", use_container_width=True):
        if not uploaded_file:
            st.error("Please upload your resume first.")
            return
        if not job_description.strip():
            st.error("Please paste a job description.")
            return

        with st.spinner("Extracting resume text..."):
            try:
                file_bytes = uploaded_file.read()
                resume_text = extract_text(file_bytes, uploaded_file.name)
            except Exception as e:
                st.error(f"Failed to read resume: {e}")
                return

        if len(resume_text.strip()) < 50:
            st.error("Resume appears to be empty or unreadable. Please upload a valid file.")
            return

        st.session_state["resume_text"] = resume_text
        st.session_state["job_description"] = job_description

        with st.spinner("Running ATS analysis..."):
            ats_score = calculate_ats_score(resume_text, job_description)
            label, color_name = get_score_label(ats_score)
            color_map = {"green": "#4CAF50", "blue": "#2196F3", "orange": "#FF9800", "red": "#F44336"}
            gauge_color = color_map.get(color_name, "#2196F3")

            resume_skills = extract_skills(resume_text)
            jd_skills = extract_skills(job_description)
            missing_skills = get_missing_skills(resume_skills, jd_skills)
            predicted_role, role_scores = classify_role(resume_text)

        st.session_state.update({
            "ats_score": ats_score,
            "label": label,
            "gauge_color": gauge_color,
            "resume_skills": resume_skills,
            "jd_skills": jd_skills,
            "missing_skills": missing_skills,
            "predicted_role": predicted_role,
            "role_scores": role_scores,
            "analyzed": True,
        })
        st.rerun()

    if st.session_state.get("analyzed"):
        ats_score = st.session_state["ats_score"]
        label = st.session_state["label"]
        gauge_color = st.session_state["gauge_color"]
        resume_skills = st.session_state["resume_skills"]
        jd_skills = st.session_state["jd_skills"]
        missing_skills = st.session_state["missing_skills"]
        predicted_role = st.session_state["predicted_role"]
        role_scores = st.session_state["role_scores"]
        resume_text = st.session_state["resume_text"]
        job_description = st.session_state["job_description"]

        st.success(f"✅ Analysis complete! Your ATS Score: **{ats_score}/100** — {label}")

        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📊 Dashboard",
            "🛠️ Skills Analysis",
            "🤖 AI Feedback",
            "✍️ Better Bullets",
            "❓ Interview Prep",
            "📝 Cover Letter",
        ])

        with tab1:
            st.subheader("Dashboard Overview")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("ATS Score", f"{ats_score}/100", label)
            m2.metric("Resume Skills", len(resume_skills))
            m3.metric("Missing Skills", len(missing_skills), delta=f"-{len(missing_skills)}", delta_color="inverse")
            m4.metric("Predicted Role", predicted_role)

            st.plotly_chart(render_gauge(ats_score, label, gauge_color), use_container_width=True)

            col_a, col_b = st.columns(2)
            with col_a:
                st.plotly_chart(render_skills_chart(resume_skills, missing_skills), use_container_width=True)
            with col_b:
                st.plotly_chart(render_role_chart(role_scores), use_container_width=True)

            st.subheader("📄 Extracted Resume Text (Preview)")
            with st.expander("View extracted text"):
                st.text(resume_text[:2000] + ("..." if len(resume_text) > 2000 else ""))

        with tab2:
            st.subheader("🛠️ Skills Analysis")
            col_s1, col_s2, col_s3 = st.columns(3)

            with col_s1:
                st.markdown("### ✅ Skills Found in Resume")
                if resume_skills:
                    for skill in resume_skills:
                        st.markdown(f"- `{skill}`")
                else:
                    st.info("No recognized skills found in resume.")

            with col_s2:
                st.markdown("### 📋 Skills in Job Description")
                if jd_skills:
                    for skill in jd_skills:
                        st.markdown(f"- `{skill}`")
                else:
                    st.info("No recognized skills found in job description.")

            with col_s3:
                st.markdown("### ❌ Missing Skills (Add to Resume)")
                if missing_skills:
                    for skill in missing_skills:
                        st.markdown(f"- `{skill}`")
                else:
                    st.success("Great! Your resume covers all detected skills from the job description.")

            st.markdown("---")
            st.markdown("### 🎯 Predicted Job Role")
            st.markdown(f"**{predicted_role}**")
            role_df = pd.DataFrame(list(role_scores.items()), columns=["Role", "Match %"])
            role_df = role_df.sort_values("Match %", ascending=False)
            st.dataframe(role_df, use_container_width=True, hide_index=True)

        with tab3:
            st.subheader("🤖 AI-Powered Resume Feedback")
            st.info("This uses Google Gemini to provide personalized feedback based on your resume and the job description.")
            if st.button("Generate AI Feedback", key="feedback_btn"):
                with st.spinner("Gemini is analyzing your resume..."):
                    try:
                        feedback = get_resume_feedback(resume_text, job_description, ats_score)
                        st.session_state["feedback"] = feedback
                    except Exception as e:
                        st.error(f"AI Error: {e}")
            if st.session_state.get("feedback"):
                st.markdown(st.session_state["feedback"])

        with tab4:
            st.subheader("✍️ Improved Resume Bullet Points")
            st.info("Gemini will rewrite your bullet points using strong action verbs and quantifiable results.")
            if st.button("Improve My Bullets", key="bullets_btn"):
                with st.spinner("Rewriting bullet points..."):
                    try:
                        bullets = get_improved_bullets(resume_text)
                        st.session_state["bullets"] = bullets
                    except Exception as e:
                        st.error(f"AI Error: {e}")
            if st.session_state.get("bullets"):
                st.markdown(st.session_state["bullets"])

        with tab5:
            st.subheader("❓ Interview Question Generator")
            st.info("Get targeted interview questions based on your resume and the job description.")
            if st.button("Generate Interview Questions", key="iq_btn"):
                with st.spinner("Generating questions..."):
                    try:
                        iq = generate_interview_questions(resume_text, job_description)
                        st.session_state["interview_qs"] = iq
                    except Exception as e:
                        st.error(f"AI Error: {e}")
            if st.session_state.get("interview_qs"):
                st.markdown(st.session_state["interview_qs"])

        with tab6:
            st.subheader("📝 Cover Letter Generator")
            st.info("Generate a personalized, keyword-optimized cover letter.")
            company_name = st.text_input("Company Name (optional)", placeholder="e.g. Google, OpenAI...")
            if st.button("Generate Cover Letter", key="cl_btn"):
                with st.spinner("Writing your cover letter..."):
                    try:
                        cl = generate_cover_letter(resume_text, job_description, company_name)
                        st.session_state["cover_letter"] = cl
                    except Exception as e:
                        st.error(f"AI Error: {e}")
            if st.session_state.get("cover_letter"):
                st.markdown("---")
                st.markdown(st.session_state["cover_letter"])
                st.download_button(
                    label="⬇️ Download Cover Letter",
                    data=st.session_state["cover_letter"],
                    file_name="cover_letter.txt",
                    mime="text/plain",
                )


if __name__ == "__main__":
    main()
