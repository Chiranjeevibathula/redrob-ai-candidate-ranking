import json
import time
from pathlib import Path

import pandas as pd
import streamlit as st

from rank_candidates import score_candidate, reason


st.set_page_config(
    page_title="RankForge AI Demo",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1180px;
}
.hero {
    padding: 2.2rem;
    border-radius: 26px;
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 48%, #EC4899 100%);
    color: white;
    margin-bottom: 1.4rem;
    box-shadow: 0 20px 60px rgba(124, 58, 237, 0.25);
}
.hero h1 {
    font-size: 3.1rem;
    margin-bottom: 0.2rem;
    line-height: 1.05;
}
.hero h3 {
    margin-top: 0.4rem;
    font-size: 1.2rem;
}
.hero p {
    font-size: 1.02rem;
    opacity: 0.96;
}
.card {
    padding: 1.15rem;
    border-radius: 20px;
    background: rgba(124, 58, 237, 0.08);
    border: 1px solid rgba(124, 58, 237, 0.35);
    min-height: 128px;
}
.card h3 {
    color: #A855F7;
    margin-bottom: 0.35rem;
}
.card p {
    margin: 0;
    font-size: 0.92rem;
}
.kpi {
    padding: 1.2rem;
    border-radius: 18px;
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(168, 85, 247, 0.45);
    text-align: center;
}
.kpi h2 {
    color: #A855F7;
    margin: 0;
    font-size: 2rem;
}
.kpi p {
    margin-top: 0.25rem;
    font-size: 0.88rem;
}
.info-box {
    padding: 1rem 1.15rem;
    border-radius: 16px;
    background: rgba(59, 130, 246, 0.10);
    border: 1px solid rgba(59, 130, 246, 0.30);
    margin-bottom: 1rem;
}
.success-box {
    padding: 1rem 1.15rem;
    border-radius: 16px;
    background: rgba(34, 197, 94, 0.10);
    border: 1px solid rgba(34, 197, 94, 0.35);
    margin-bottom: 1rem;
}
.footer {
    color: #9CA3AF;
    font-size: 0.85rem;
    margin-top: 2rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def init_state():
    if "results_df" not in st.session_state:
        st.session_state.results_df = None
    if "processed_count" not in st.session_state:
        st.session_state.processed_count = 0
    if "skipped_count" not in st.session_state:
        st.session_state.skipped_count = 0
    if "runtime_sec" not in st.session_state:
        st.session_state.runtime_sec = 0.0


def hero_section():
    st.markdown(
        """
        <div class="hero">
            <h1>🎯 RankForge AI</h1>
            <h3>Candidate Ranking System built by Team RankForge AI</h3>
            <p>
            This demo shows an AI-powered recruiter assistant that reads candidate profiles,
            evaluates technical fit, career quality, behavioral signals, and risk factors,
            then produces an explainable ranked shortlist.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def overview_cards():
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="kpi"><h2>100K+</h2><p>Original Candidate Scale</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="kpi"><h2>Top-N</h2><p>Ranked Shortlist</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="kpi"><h2>Multi</h2><p>Signal Evaluation</p></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="kpi"><h2>Explain</h2><p>Ranking Reasoning</p></div>', unsafe_allow_html=True)


def explain_project():
    st.subheader("What this project does")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="card">
                <h3>1. Reads Candidate Profiles</h3>
                <p>Accepts JSONL candidate data and processes profiles line by line.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="card">
                <h3>2. Scores Multiple Signals</h3>
                <p>Combines technical relevance, retrieval/ranking skills, production experience,
                behavioral engagement, and risk penalties.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            """
            <div class="card">
                <h3>3. Produces a Shortlist</h3>
                <p>Returns ranked candidates with score and plain-English reasoning for recruiters.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def read_jsonl(file_obj, max_profiles):
    count = 0
    for raw_line in file_obj:
        if isinstance(raw_line, bytes):
            raw_line = raw_line.decode("utf-8", errors="ignore")

        raw_line = raw_line.strip()
        if not raw_line:
            continue

        yield raw_line

        count += 1
        if max_profiles and count >= max_profiles:
            break


def run_ranking(file_obj, top_n, max_profiles):
    rows = []
    skipped = 0
    processed = 0

    progress = st.progress(0)
    status = st.empty()
    start = time.time()

    for idx, raw_line in enumerate(read_jsonl(file_obj, max_profiles), start=1):
        try:
            candidate = json.loads(raw_line)
            score, features = score_candidate(candidate)
            rows.append(
                {
                    "candidate_id": candidate.get("candidate_id", ""),
                    "score": float(score),
                    "reasoning": reason(candidate, features),
                }
            )
            processed += 1
        except Exception:
            skipped += 1

        if idx % 100 == 0:
            status.info(f"Processed {idx:,} profiles...")
            if max_profiles:
                progress.progress(min(idx / max_profiles, 0.98))

    rows.sort(key=lambda item: (-item["score"], item["candidate_id"]))

    ranked_rows = []
    for rank, item in enumerate(rows[:top_n], start=1):
        ranked_rows.append(
            {
                "rank": rank,
                "candidate_id": item["candidate_id"],
                "score": round(item["score"], 6),
                "reasoning": item["reasoning"],
            }
        )

    progress.progress(1.0)
    runtime = time.time() - start

    st.session_state.results_df = pd.DataFrame(ranked_rows)
    st.session_state.processed_count = processed
    st.session_state.skipped_count = skipped
    st.session_state.runtime_sec = runtime

    status.success(f"Ranking completed: {processed:,} profiles processed, {skipped:,} skipped, {runtime:.2f}s runtime.")


def load_demo_sample():
    sample_path = Path("sample_candidates.jsonl")
    if not sample_path.exists():
        st.error("sample_candidates.jsonl was not found in the project folder.")
        return

    with sample_path.open("r", encoding="utf-8") as f:
        run_ranking(f, top_n=50, max_profiles=500)


def show_results():
    df = st.session_state.results_df

    if df is None or df.empty:
        return

    st.markdown(
        """
        <div class="success-box">
        <b>Ranking Output:</b> The table below shows the best candidate matches.
        Each row contains rank, candidate ID, score, and recruiter-friendly reasoning.
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Profiles Processed", f"{st.session_state.processed_count:,}")
    m2.metric("Candidates Displayed", f"{len(df):,}")
    m3.metric("Best Score", f"{df['score'].max():.4f}")
    m4.metric("Runtime", f"{st.session_state.runtime_sec:.2f}s")

    st.subheader("Ranked Candidate Shortlist")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.download_button(
        "Download Ranked Candidates CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="rankforge_ranked_candidates.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.subheader("Score Trend")
    chart_df = df[["rank", "score"]].set_index("rank")
    st.line_chart(chart_df)

    st.subheader("Candidate Explanation Viewer")
    selected_id = st.selectbox(
        "Choose a candidate to inspect",
        df["candidate_id"].astype(str).tolist(),
        key="candidate_selector",
    )

    selected_row = df[df["candidate_id"].astype(str) == selected_id]
    if not selected_row.empty:
        row = selected_row.iloc[0]
        st.markdown(f"**Rank:** {row['rank']}")
        st.markdown(f"**Candidate ID:** `{row['candidate_id']}`")
        st.markdown(f"**Score:** `{row['score']}`")
        st.markdown(f"**Reasoning:** {row['reasoning']}")


def main():
    init_state()
    hero_section()
    overview_cards()

    st.markdown("---")
    explain_project()

    st.markdown("---")
    st.subheader("Live Demo")

    st.markdown(
        """
        <div class="info-box">
        <b>Important:</b> The original challenge file is very large. For a live portfolio demo,
        use a small JSONL sample such as <b>sample_candidates.jsonl</b>. The same ranking engine
        is used; only the demo input size is reduced for browser speed.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Demo Controls")
        top_n = st.slider("Candidates to show", min_value=10, max_value=100, value=50, step=10)
        max_profiles = st.number_input(
            "Maximum profiles to process",
            min_value=50,
            max_value=200000,
            value=10000,
            step=500,
        )
        st.markdown("---")
        st.caption("For deployment, keep a small sample JSONL in the repository.")

    col_a, col_b = st.columns([2, 1])

    with col_a:
        uploaded_file = st.file_uploader(
            "Upload a candidates JSONL sample",
            type=["jsonl"],
            help="Use sample_candidates.jsonl for portfolio testing. The full dataset can be ranked from the command line.",
        )

    with col_b:
        st.write("")
        st.write("")
        use_sample = st.button("Use Built-in Sample", use_container_width=True)

    run_clicked = st.button("Run Ranking", type="primary", use_container_width=True)

    if use_sample:
        load_demo_sample()

    if run_clicked:
        if uploaded_file is None:
            st.error("Please upload a JSONL sample file or click 'Use Built-in Sample'.")
        else:
            run_ranking(uploaded_file, top_n=top_n, max_profiles=max_profiles)

    show_results()

    st.markdown("---")
    st.markdown(
        """
        <div class="footer">
        Built by Chiranjeevi Bathula · Team RankForge AI · AI · NLP · Information Retrieval · Ranking Systems
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
