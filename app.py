import streamlit as st
import time
import os
import json

from utils.pdf_reader import extract_text_from_pdf
from utils.summarizer import (
    generate_simple_summary,
    extract_key_findings,
    extract_keywords,
    generate_slide_content,
    answer_question,
    compare_papers,
    generate_citation,
    find_research_gaps,
)
from utils.ppt_generator import get_pptx_bytes
from utils.keyword_extractor import format_keywords_for_display, get_keyword_stats, CATEGORY_COLORS

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Paper Simplifier",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main { background-color: #0D1B2A; }
    .stApp { background-color: #0D1B2A; }

    .hero-header {
        background: linear-gradient(135deg, #0D1B2A 0%, #132638 50%, #1a0f2e 100%);
        border: 1px solid rgba(0,194,255,0.2);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        text-align: center;
    }
    .hero-title {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00C2FF, #7B2FFF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        color: #8899AA;
        font-size: 1.05rem;
        font-weight: 400;
    }

    .card {
        background: #132638;
        border: 1px solid rgba(0,194,255,0.15);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    .card-title {
        color: #00C2FF;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .metric-box {
        background: linear-gradient(135deg, #132638, #0D1B2A);
        border: 1px solid rgba(0,194,255,0.2);
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #00C2FF;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #8899AA;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .keyword-tag {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 500;
        margin: 3px;
        border: 1px solid rgba(255,255,255,0.1);
    }

    .finding-item {
        background: rgba(0,194,255,0.05);
        border-left: 3px solid #00C2FF;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.6rem;
        color: #CCD6E0;
        font-size: 0.95rem;
    }

    .limitation-item {
        background: rgba(255,107,53,0.05);
        border-left: 3px solid #FF6B35;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.6rem;
        color: #CCD6E0;
        font-size: 0.95rem;
    }

    .chat-user {
        background: rgba(123,47,255,0.15);
        border: 1px solid rgba(123,47,255,0.3);
        border-radius: 12px 12px 4px 12px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        color: #E0E8F0;
        margin-left: 2rem;
    }
    .chat-assistant {
        background: rgba(0,194,255,0.08);
        border: 1px solid rgba(0,194,255,0.2);
        border-radius: 12px 12px 12px 4px;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        color: #CCD6E0;
        margin-right: 2rem;
    }

    .step-badge {
        background: linear-gradient(135deg, #00C2FF, #7B2FFF);
        color: white;
        border-radius: 50%;
        width: 28px;
        height: 28px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        font-weight: 700;
        margin-right: 0.5rem;
    }

    .stButton > button {
        background: linear-gradient(135deg, #00C2FF, #7B2FFF);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(0,194,255,0.4);
    }

    .stDownloadButton > button {
        background: linear-gradient(135deg, #00FFAA, #00C2FF);
        color: #0D1B2A;
        border: none;
        border-radius: 8px;
        font-weight: 700;
        padding: 0.7rem 2rem;
    }

    .success-banner {
        background: linear-gradient(135deg, rgba(0,255,170,0.1), rgba(0,194,255,0.1));
        border: 1px solid rgba(0,255,170,0.3);
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        color: #00FFAA;
        font-weight: 600;
    }

    div[data-testid="stSidebar"] {
        background-color: #0A1520;
        border-right: 1px solid rgba(0,194,255,0.1);
    }

    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: #132638;
        border: 1px solid rgba(0,194,255,0.2);
        color: #E0E8F0;
        border-radius: 8px;
    }

    h1, h2, h3 { color: #E0E8F0; }
    p, li { color: #CCD6E0; }

    .upload-zone {
        background: linear-gradient(135deg, rgba(0,194,255,0.05), rgba(123,47,255,0.05));
        border: 2px dashed rgba(0,194,255,0.3);
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# ─── Session State Init ──────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "pdf_text": None,
        "pdf_name": None,
        "pdf_pages": 0,
        "summary": None,
        "findings": None,
        "keywords": None,
        "slide_content": None,
        "chat_history": [],
        "paper2_text": None,
        "paper2_name": None,
        "comparison_result": None,
        "research_gaps": None,
        "analyzed": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0;">
        <div style="font-size:2.5rem">🔬</div>
        <div style="color:#00C2FF; font-weight:700; font-size:1.1rem;">Research Paper Simplifier</div>
        
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**📌 Navigation**")
    page = st.radio(
        "",
        ["🏠 Home & Upload", "📋 Analysis", "🔑 Keywords", "📊 Slides & PPT",
         "💬 Paper Chatbot", "🔄 Compare Papers", "🕳️ Research Gaps", "📝 Citations"],
        label_visibility="collapsed",
    )

    if st.session_state.analyzed:
        st.divider()
        st.markdown("**📄 Current Paper**")
        st.markdown(f"<div style='color:#00C2FF;font-size:0.85rem;'>{st.session_state.pdf_name}</div>",
                    unsafe_allow_html=True)
        st.markdown(f"<div style='color:#8899AA;font-size:0.8rem;'>{st.session_state.pdf_pages} pages</div>",
                    unsafe_allow_html=True)

        if st.button("🔄 Upload New Paper"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_session()
            st.rerun()

    st.divider()
    st.markdown("""
    <div style="color:#8899AA; font-size:0.75rem; text-align:center;">
       🏆Research Paper Simplifier v1.0<br>
    </div>
    """, unsafe_allow_html=True)


# ─── Hero Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <div class="hero-title">🔬 Research Paper Simplifier</div>
    <div class="hero-subtitle">Upload any research paper → Get summaries, insights, slides & more </div>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: HOME & UPLOAD
# ════════════════════════════════════════════════════════════════════════════════
if page == "🏠 Home & Upload":
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("### 📤 Upload Research Paper")
        st.markdown('<div class="upload-zone">', unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "Drop your PDF here",
            type=["pdf"],
            help="Upload a research paper in PDF format (max ~50 pages recommended)",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if uploaded:
            if uploaded.name != st.session_state.pdf_name:
                # New file uploaded
                with st.spinner("📖 Extracting text from PDF..."):
                    file_bytes = uploaded.read()
                    result = extract_text_from_pdf(file_bytes)

                if result["error"]:
                    st.error(f"❌ Error: {result['error']}")
                elif not result["full_text"].strip():
                    st.error("❌ Could not extract text. The PDF may be scanned/image-based.")
                else:
                    st.session_state.pdf_text = result["full_text"]
                    st.session_state.pdf_name = uploaded.name
                    st.session_state.pdf_pages = result["num_pages"]
                    st.session_state.analyzed = False
                    st.success(f"✅ Extracted {result['num_pages']} pages | {len(result['full_text'])} characters")

    

    # Analyze button
    if st.session_state.pdf_text:
        st.divider()
        st.markdown("### 🚀 Analyze Paper")

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            do_summary = st.checkbox("Simple Summary", value=True)
        with col_b:
            do_findings = st.checkbox("Key Findings", value=True)
        with col_c:
            do_keywords = st.checkbox("Keywords", value=True)

        if st.button("🔬 Analyze Paper", use_container_width=True):
            progress = st.progress(0, text="Starting analysis...")
            steps = []
            if do_summary:
                steps.append(("summary", "Generating simple summary..."))
            if do_findings:
                steps.append(("findings", "Extracting key findings..."))
            if do_keywords:
                steps.append(("keywords", "Extracting keywords..."))

            total = len(steps)
            for i, (task, msg) in enumerate(steps):
                progress.progress((i / total), text=f"⚙️ {msg}")
                if task == "summary":
                    st.session_state.summary = generate_simple_summary(st.session_state.pdf_text)
                elif task == "findings":
                    st.session_state.findings = extract_key_findings(st.session_state.pdf_text)
                elif task == "keywords":
                    st.session_state.keywords = extract_keywords(st.session_state.pdf_text)

            progress.progress(1.0, text="✅ Analysis complete!")
            time.sleep(0.5)
            progress.empty()

            st.session_state.analyzed = True
            st.markdown('<div class="success-banner">✅ Analysis complete! Navigate to other sections to explore results.</div>',
                        unsafe_allow_html=True)
            time.sleep(1)
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: ANALYSIS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📋 Analysis":
    if not st.session_state.analyzed:
        st.warning("⚠️ Please upload and analyze a paper first from the Home page.")
        st.stop()

    # Summary Section
    if st.session_state.summary:
        st.markdown("## 📝 Simple Summary")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(st.session_state.summary)
        st.markdown("</div>", unsafe_allow_html=True)

    # Metrics
    if st.session_state.findings:
        f = st.session_state.findings
        st.markdown("## 🔍 Key Findings")

        m1, m2, m3, m4 = st.columns(4)
        for col, label, value in [
            (m1, "Title", f.get("title", "N/A")[:30] + "..."),
            (m2, "Domain", f.get("domain", "N/A")),
            (m3, "Year", f.get("year", "N/A")),
            (m4, "Authors", str(f.get("authors", "N/A"))[:25] + "..."),
        ]:
            col.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">{label}</div>
                <div style="color:#E0E8F0; font-weight:600; font-size:0.9rem; margin-top:0.3rem;">{value}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🎯 Objective")
            st.markdown(f'<div class="card">{f.get("objective", "N/A")}</div>', unsafe_allow_html=True)

            st.markdown("#### 🔬 Methodology")
            st.markdown(f'<div class="card">{f.get("methodology", "N/A")}</div>', unsafe_allow_html=True)

            st.markdown("#### 💾 Dataset")
            st.markdown(f'<div class="card">{f.get("dataset", "N/A")}</div>', unsafe_allow_html=True)

        with col2:
            st.markdown("#### 📊 Results")
            for r in f.get("results", []):
                st.markdown(f'<div class="finding-item">✓ {r}</div>', unsafe_allow_html=True)

            st.markdown("#### ✅ Conclusion")
            st.markdown(f'<div class="card">{f.get("conclusion", "N/A")}</div>', unsafe_allow_html=True)

        # Limitations
        st.markdown("#### ⚠️ Limitations")
        lim_col1, lim_col2 = st.columns(2)
        limitations = f.get("limitations", [])
        future = f.get("future_work", [])
        for i, lim in enumerate(limitations):
            col = lim_col1 if i % 2 == 0 else lim_col2
            col.markdown(f'<div class="limitation-item">⚠️ {lim}</div>', unsafe_allow_html=True)

        st.markdown("#### 🚀 Future Work")
        for fw in future:
            st.markdown(f'<div class="finding-item">→ {fw}</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: KEYWORDS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "🔑 Keywords":
    if not st.session_state.analyzed or not st.session_state.keywords:
        st.warning("⚠️ Please analyze a paper first.")
        st.stop()

    keywords = st.session_state.keywords
    formatted = format_keywords_for_display(keywords)
    stats = get_keyword_stats(keywords)

    st.markdown("## 🔑 Keywords & Concepts")

    # Stats row
    s1, s2, s3 = st.columns(3)
    s1.markdown(f'<div class="metric-box"><div class="metric-value">{stats["total"]}</div><div class="metric-label">Total Keywords</div></div>', unsafe_allow_html=True)
    s2.markdown(f'<div class="metric-box"><div class="metric-value">{stats["high_importance"]}</div><div class="metric-label">High Importance</div></div>', unsafe_allow_html=True)
    s3.markdown(f'<div class="metric-box"><div class="metric-value">{len(stats["categories"])}</div><div class="metric-label">Categories</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Category legend
    st.markdown("#### Category Legend")
    legend_html = ""
    for cat, color in CATEGORY_COLORS.items():
        count = stats["categories"].get(cat, 0)
        if count > 0:
            legend_html += f'<span class="keyword-tag" style="background:{color}22; border-color:{color}; color:{color};">{cat} ({count})</span>'
    st.markdown(legend_html, unsafe_allow_html=True)

    st.divider()

    # All keywords
    st.markdown("#### All Keywords")
    tags_html = ""
    for kw in formatted:
        size = "1rem" if kw["importance"] == "high" else "0.85rem"
        weight = "600" if kw["importance"] == "high" else "400"
        tags_html += f"""<span class="keyword-tag" style="background:{kw['color']}22; 
            border-color:{kw['color']}; color:{kw['color']}; 
            font-size:{size}; font-weight:{weight};">
            {kw['term']}
        </span>"""
    st.markdown(tags_html, unsafe_allow_html=True)

    st.divider()

    # Table view
    st.markdown("#### Detailed View")
    import pandas as pd
    df = pd.DataFrame([{
        "Term": k.get("term", ""),
        "Category": k.get("category", ""),
        "Importance": k.get("importance", ""),
    } for k in keywords])
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Download
    csv = df.to_csv(index=False)
    st.download_button("📥 Download Keywords CSV", csv, "keywords.csv", "text/csv")


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: SLIDES & PPT
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📊 Slides & PPT":
    if not st.session_state.analyzed:
        st.warning("⚠️ Please analyze a paper first.")
        st.stop()

    st.markdown("## 📊 Presentation Generator")

    if not st.session_state.slide_content:
        st.info("💡 Click below to generate presentation content from your paper.")

        if st.button("🎨 Generate Slide Content", use_container_width=True):
            with st.spinner("✨ Generating slide content..."):
                findings = st.session_state.findings or {}
                st.session_state.slide_content = generate_slide_content(
                    st.session_state.pdf_text, findings
                )
            st.success("✅ Slide content generated!")
            st.rerun()

    if st.session_state.slide_content:
        sc = st.session_state.slide_content

        # Preview slides
        st.markdown("### 👁️ Slide Preview")

        slide_icons = {
            "title_slide": "🎯",
            "problem_slide": "❓",
            "methodology_slide": "🔬",
            "findings_slide": "💡",
            "results_slide": "📊",
            "conclusion_slide": "✅",
            "future_slide": "🚀",
        }

        tabs = st.tabs(["Title", "Problem", "Methodology", "Findings", "Results", "Conclusion", "Future"])
        slide_keys = list(slide_icons.keys())

        for tab, key in zip(tabs, slide_keys):
            with tab:
                if key in sc:
                    data = sc[key]
                    if key == "title_slide":
                        st.markdown(f"""
                        <div style="background:linear-gradient(135deg,#0D1B2A,#132638);
                                    border:1px solid rgba(0,194,255,0.3); border-radius:12px;
                                    padding:2rem; text-align:center; min-height:200px;">
                            <div style="color:#8899AA;font-size:0.8rem;letter-spacing:2px;">RESEARCH PAPER</div>
                            <div style="color:#E0E8F0;font-size:1.6rem;font-weight:700;margin:0.5rem 0;">{data.get('title','')}</div>
                            <div style="color:#00C2FF;font-size:1rem;margin-bottom:1rem;">{data.get('subtitle','')}</div>
                            <div style="color:#8899AA;font-size:0.85rem;">{data.get('authors','')} | {data.get('year','')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        title = data.get("title", "")
                        points = data.get("points", [])
                        st.markdown(f"""
                        <div style="background:#132638; border:1px solid rgba(0,194,255,0.2);
                                    border-left:4px solid #00C2FF; border-radius:12px; padding:1.5rem;">
                            <div style="color:#E0E8F0;font-size:1.3rem;font-weight:700;margin-bottom:1rem;">{slide_icons.get(key,'')} {title}</div>
                        """, unsafe_allow_html=True)
                        for pt in points:
                            st.markdown(f'<div class="finding-item">▸ {pt}</div>', unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

        st.divider()

        # Download PPT
        st.markdown("### 📥 Download Presentation")
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("""
            <div class="card">
                <div style="color:#E0E8F0; font-weight:600;">📊 PowerPoint Presentation</div>
                <div style="color:#8899AA; font-size:0.85rem; margin-top:0.3rem;">
                    8 slides • Dark theme • Ready to present
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            with st.spinner("Preparing PPT..."):
                ppt_bytes = get_pptx_bytes(sc, st.session_state.summary or "")
            paper_name = (st.session_state.pdf_name or "paper").replace(".pdf", "")
            st.download_button(
                "⬇️ Download .PPTX",
                ppt_bytes,
                f"{paper_name}_slides.pptx",
                "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True,
            )


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: CHATBOT
# ════════════════════════════════════════════════════════════════════════════════
elif page == "💬 Paper Chatbot":
    if not st.session_state.pdf_text:
        st.warning("⚠️ Please upload a paper first.")
        st.stop()

    st.markdown("## 💬 Paper Chatbot")
    st.markdown(f"""
    <div class="card">
        <div style="color:#8899AA; font-size:0.9rem;">
            🤖 Ask me anything about <strong style="color:#00C2FF;">{st.session_state.pdf_name}</strong>. 
            I'll answer based only on the paper content.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Suggested questions
    st.markdown("**💡 Suggested Questions:**")
    suggestions = [
        "What is the main contribution of this paper?",
        "What dataset was used in this study?",
        "What are the key limitations?",
        "How does this compare to previous work?",
        "What are the future research directions?",
        "Explain the methodology in simple terms",
    ]
    cols = st.columns(3)
    for i, q in enumerate(suggestions):
        if cols[i % 3].button(q, key=f"sugg_{i}", use_container_width=True):
            st.session_state.chat_history.append({"role": "user", "content": q})
            with st.spinner("🤔 Thinking..."):
                answer = answer_question(
                    st.session_state.pdf_text,
                    q,
                    st.session_state.chat_history[:-1],
                )
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

    st.divider()

    # Chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f'<div class="chat-user">👤 {msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-assistant">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

    # Input
    st.markdown("<br>", unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Ask a question about the paper...", placeholder="e.g., What is the main finding?")
        col1, col2 = st.columns([4, 1])
        submitted = col2.form_submit_button("Send 📤", use_container_width=True)

        if submitted and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.spinner("🤔 Analyzing paper..."):
                answer = answer_question(
                    st.session_state.pdf_text,
                    user_input,
                    st.session_state.chat_history[:-1],
                )
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: COMPARE PAPERS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "🔄 Compare Papers":
    st.markdown("## 🔄 Compare Research Papers")

    if not st.session_state.pdf_text:
        st.warning("⚠️ Please upload Paper 1 from the Home page first.")
        st.stop()

    st.markdown(f"""
    <div class="card">
        <div style="color:#00C2FF; font-weight:600;">Paper 1 (Loaded)</div>
        <div style="color:#E0E8F0;">{st.session_state.pdf_name}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Upload Paper 2 for Comparison")
    uploaded2 = st.file_uploader("Upload second PDF", type=["pdf"], key="paper2_upload")

    if uploaded2:
        if uploaded2.name != st.session_state.paper2_name:
            with st.spinner("Extracting Paper 2..."):
                bytes2 = uploaded2.read()
                result2 = extract_text_from_pdf(bytes2)
            if not result2["error"] and result2["full_text"].strip():
                st.session_state.paper2_text = result2["full_text"]
                st.session_state.paper2_name = uploaded2.name
                st.session_state.comparison_result = None
                st.success(f"✅ Paper 2 loaded: {uploaded2.name}")

    if st.session_state.paper2_text:
        st.markdown(f"""
        <div class="card">
            <div style="color:#7B2FFF; font-weight:600;">Paper 2 (Loaded)</div>
            <div style="color:#E0E8F0;">{st.session_state.paper2_name}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🔄 Compare Papers", use_container_width=True):
            with st.spinner("🤔 Comparing papers... This may take a moment."):
                st.session_state.comparison_result = compare_papers(
                    st.session_state.pdf_text,
                    st.session_state.paper2_text,
                    st.session_state.pdf_name,
                    st.session_state.paper2_name,
                )
            st.rerun()

    if st.session_state.comparison_result:
        st.markdown("### 📊 Comparison Results")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(st.session_state.comparison_result)
        st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            "📥 Download Comparison Report",
            st.session_state.comparison_result,
            "comparison_report.md",
            "text/markdown",
        )


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: RESEARCH GAPS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "🕳️ Research Gaps":
    if not st.session_state.analyzed:
        st.warning("⚠️ Please analyze a paper first.")
        st.stop()

    st.markdown("## 🕳️ Research Gap Finder")
    st.markdown("""
    <div class="card">
        <div style="color:#8899AA;">
            Identify limitations, unexplored areas, and future research opportunities in this paper.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.research_gaps:
        if st.button("🔍 Find Research Gaps", use_container_width=True):
            with st.spinner("🔭 Analyzing research gaps..."):
                st.session_state.research_gaps = find_research_gaps(
                    st.session_state.pdf_text,
                    st.session_state.findings or {},
                )
            st.rerun()

    if st.session_state.research_gaps:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(st.session_state.research_gaps)
        st.markdown("</div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        col1.download_button(
            "📥 Download Report",
            st.session_state.research_gaps,
            "research_gaps.md",
            "text/markdown",
            use_container_width=True,
        )
        if col2.button("🔄 Re-analyze", use_container_width=True):
            st.session_state.research_gaps = None
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE: CITATIONS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📝 Citations":
    if not st.session_state.findings:
        st.warning("⚠️ Please analyze a paper first to extract paper metadata.")
        st.stop()

    st.markdown("## 📝 Citation Generator")

    findings = st.session_state.findings
    st.markdown("### 📄 Paper Information")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Title:** {findings.get('title', 'Unknown')}")
        st.markdown(f"**Authors:** {findings.get('authors', 'Unknown')}")
    with col2:
        st.markdown(f"**Year:** {findings.get('year', 'Unknown')}")
        st.markdown(f"**Domain:** {findings.get('domain', 'Unknown')}")

    st.divider()

    citation_style = st.selectbox("Select Citation Style", ["APA", "IEEE", "MLA"])

    if st.button(f"📝 Generate {citation_style} Citation", use_container_width=True):
        with st.spinner(f"Generating {citation_style} citation..."):
            citation = generate_citation(findings, citation_style)

        st.markdown(f"### {citation_style} Citation")
        st.markdown(f"""
        <div class="card" style="border-color:rgba(0,255,170,0.3);">
            <div style="color:#00FFAA; font-family:monospace; font-size:0.95rem; line-height:1.7;">
                {citation}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.code(citation, language="")
        st.download_button(
            f"📥 Download {citation_style} Citation",
            citation,
            f"citation_{citation_style.lower()}.txt",
            "text/plain",
        )
