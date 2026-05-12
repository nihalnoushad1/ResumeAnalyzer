import streamlit as st
import pandas as pd
from config import STRONG_MATCH_THRESHOLD, PREVIEW_CHAR_LIMIT


def score_color_class(score):
    if score >= 60:
        return "high"
    if score >= 35:
        return "mid"
    return "low"


def render_rank_card(item):
    rank = item["Rank"]
    score = item["Score"]
    filename = item["Filename"]
    color = score_color_class(score)
    badge_map = {1: "rank-1", 2: "rank-2", 3: "rank-3"}
    badge_class = badge_map.get(rank, "rank-default")

    st.markdown(f"""
    <div class="rank-card">
        <div class="rank-badge {badge_class}">#{rank}</div>
        <div class="rank-info">
            <div class="rank-filename">{filename}</div>
            <div class="rank-score-text">Match Score · {score}%</div>
        </div>
        <div class="score-bar-container">
            <div class="score-bar-bg">
                <div class="score-bar-fill bar-{color}" style="width: {score}%"></div>
            </div>
        </div>
        <div class="score-value score-{color}">{score}%</div>
    </div>
    """, unsafe_allow_html=True)


def render_metric_cards(results):
    scores = [r["Score"] for r in results]
    avg_score = sum(scores) / len(scores)
    top_score = max(scores)
    strong = sum(1 for s in scores if s >= STRONG_MATCH_THRESHOLD)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(results)}</div>
            <div class="metric-label">Resumes Analyzed</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{top_score}%</div>
            <div class="metric-label">Top Match</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{avg_score:.1f}%</div>
            <div class="metric-label">Average Score</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{strong}</div>
            <div class="metric-label">Strong Matches (≥{STRONG_MATCH_THRESHOLD}%)</div>
        </div>
        """, unsafe_allow_html=True)


def render_results_tabs(results):
    tab_rank, tab_table, tab_preview = st.tabs(["📊 Rankings", "📋 Data Table", "🔍 Resume Preview"])

    with tab_rank:
        st.markdown("### Candidate Rankings")
        for item in results:
            render_rank_card(item)

    with tab_table:
        st.markdown("### Detailed Results")
        df = pd.DataFrame([{
            "Rank": r["Rank"],
            "Filename": r["Filename"],
            "Match Score (%)": r["Score"],
        } for r in results])
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Results as CSV",
            data=csv,
            file_name="resume_rankings.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with tab_preview:
        st.markdown("### Resume Text Preview")
        options = {r["Filename"]: r["Text"] for r in results}
        selected = st.selectbox("Select a resume to preview", list(options.keys()))
        if selected:
            with st.expander(f"📄 {selected}", expanded=True):
                st.text(options[selected][:PREVIEW_CHAR_LIMIT])


def render_score_chart(results):
    st.markdown("### Score Distribution")
    chart_df = pd.DataFrame({
        "Candidate": [r["Filename"] for r in results],
        "Score": [r["Score"] for r in results],
    }).set_index("Candidate")
    st.bar_chart(chart_df, color="#6366f1")


def render_empty_state():
    st.markdown("""
    <div class="empty-state">
        <div class="empty-state-icon">📄</div>
        <div class="empty-state-text">No analysis yet</div>
        <div class="empty-state-sub">Upload resumes and a job description in the sidebar, then click Analyze.</div>
    </div>
    """, unsafe_allow_html=True)
