import streamlit as st
import html
from ml_model import analyze_email_with_ai

st.set_page_config(page_title="Phishing Detector", layout="wide")

st.markdown("""
<style>
    .main .block-container {
        max-width: none;
        width: 100%;
        padding-left: 2rem;
        padding-right: 2rem;
    }
    .risk-inner {
        width: 90px; height: 90px;
        border-radius: 50%;
        background-color: #262c3a;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .badge-safe { background-color: rgba(0, 255, 0, 0.1); color: #00ff00; padding: 2px 8px; border-radius: 4px; font-size: 12px; border: 1px solid #00ff00;}
    .badge-suspicious { background-color: rgba(255, 212, 59, 0.12); color: #ffd43b; padding: 2px 8px; border-radius: 4px; font-size: 12px; border: 1px solid #ffd43b;}
    .badge-flagged { background-color: rgba(255, 0, 0, 0.1); color: #ff4b4b; padding: 2px 8px; border-radius: 4px; font-size: 12px; border: 1px solid #ff4b4b;}
    .url-row { display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 14px; align-items: center;}
    .url-text { word-break: break-all; margin-right: 10px; color: #ccc;}
    div[data-testid="stButton"] > button[kind="primary"] {
        border: 1px solid rgba(80, 120, 255, 0.55) !important;
        transition: box-shadow 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="stButton"] > button[kind="primary"]:hover {
        border-color: #4f8bff !important;
        box-shadow: 0 0 0 2px rgba(79, 139, 255, 0.42), 0 0 24px rgba(79, 139, 255, 0.52) !important;
    }
    div[data-testid="stTextArea"] {
        margin-top: -2px;
        position: relative;
        z-index: 1;
        overflow: visible !important;
    }
    div[data-testid="stTextArea"]:focus-within {
        z-index: 25;
    }
    div[data-testid="stTextArea"] > div {
        overflow: visible !important;
    }
    div[data-testid="stTextArea"] textarea {
        min-height: 468px !important;
        height: 468px !important;
        resize: none !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        background: #111723 !important;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.03), 0 10px 30px rgba(0,0,0,0.18) !important;
    }
    div[data-testid="stTextArea"] textarea:focus,
    div[data-testid="stTextArea"] textarea:focus-visible {
        outline: none !important;
        border-color: rgba(255, 255, 255, 0.14) !important;
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.03), 0 10px 30px rgba(0,0,0,0.18) !important;
    }
</style>
""", unsafe_allow_html=True)

if "step" not in st.session_state:
    st.session_state.step = "input"

if st.session_state.step == "input":
    with st.container(border=True):
        header_left, header_right = st.columns([6, 1], vertical_alignment="bottom")
        with header_left:
            st.markdown("<h3 style='margin-bottom: 0;'>Phishing Detector</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #888; font-size: 14px; margin-top: 0;'>Analyze suspicious email content.</p>", unsafe_allow_html=True)
        with header_right:
            analyze_now = st.button("ANALYZE NOW", type="primary", use_container_width=True)

        email_content = st.text_area("Email Input Area", placeholder="Paste Email Here...", height=468, label_visibility="collapsed")

        if analyze_now:
            if email_content:
                st.session_state.raw_email = email_content
                st.session_state.step = "analyzing"
                st.rerun()
            else:
                st.warning("Please paste an email first.")

elif st.session_state.step == "analyzing":
    st.write("<br><br>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("<h3 style='text-align: center;'>Phishing Detector</h3>", unsafe_allow_html=True)
        st.write("<br><br>", unsafe_allow_html=True)
        
        with st.spinner("Analyzing email content, URLs, screenshots, NLP, and vision model..."):
            results = analyze_email_with_ai(st.session_state.raw_email)
            st.session_state.final_data = results
            st.session_state.step = "results"
            
        st.write("<br><br>", unsafe_allow_html=True)
        st.rerun()

elif st.session_state.step == "results":
    data = st.session_state.final_data
    
    with st.container(border=True):
        st.markdown("<h3 style='text-align: center;'>Phishing Detector</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #888; font-size: 12px; letter-spacing: 2px;'>RESULT SECTION</p>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            with st.container(border=True):
                st.markdown("⚠️ **RISK ASSESSMENT**")

                classification = data.get('classification', data['risk_level'])
                stacked_scores = data.get('stacked_scores', {})
                circle_css = f"""
                <div style="display: flex; align-items: center; justify-content: center; margin-top: 10px;">
                    <div style="width: 120px; height: 120px; border-radius: 50%; background: conic-gradient({data['color']} {data['risk_score']}%, #333 0); display: flex; align-items: center; justify-content: center; border: 5px solid #1e232f; margin: 0 auto;">
                        <div class="risk-inner">
                            <span style="font-size: 24px; font-weight: bold; color: {data['color']};">{data['risk_score']}%</span>
                        </div>
                    </div>
                </div>
                """
                st.markdown(circle_css, unsafe_allow_html=True)
                st.markdown(f"<p style='text-align: center; color: {data['color']}; font-weight: bold; margin-top: 10px;'>{classification}</p>", unsafe_allow_html=True)
                st.markdown(
                    f"<p style='font-size: 12px; color: #ccc; margin-bottom: 2px;'>Fused Score: <span style='color:{data['color']}; font-weight:700;'>{stacked_scores.get('fused_risk_score', data['risk_score'])}%</span></p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<p style='font-size: 12px; color: #ccc; margin-bottom: 2px;'>BERT NLP: {stacked_scores.get('bert_nlp_risk_score', 0):.2f}% | MobileNetV2: {stacked_scores.get('mobilenet_vision_risk_score', 0):.2f}% | URL Analyzer: {stacked_scores.get('url_analyzer_risk_score', 0):.2f}%</p>",
                    unsafe_allow_html=True,
                )

        with col2:
            with st.container(border=True):
                st.markdown("☑️ **NLP ANALYSIS**")
                nlp_summary = data.get('nlp_summary', {})
                nlp_score = nlp_summary.get('bert_nlp_risk_score', 0.0)
                nlp_assessment = nlp_summary.get('assessment', 'SAFE')
                nlp_assessment_color = "#ff4b4b" if nlp_assessment == "DANGER" else "#ffd43b" if nlp_assessment == "SUSPICIOUS" else "#00ff00"
                st.markdown(
                    f"<p style='font-size: 13px; color: #ccc; margin-bottom: 4px;'>BERT NLP Risk Score: <span style='font-weight:700; color:{nlp_assessment_color};'>{nlp_score:.2f}%</span></p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<p style='font-size: 13px; color: #ccc; margin-bottom: 8px;'>Assessment: <span style='font-weight:700; color:{nlp_assessment_color};'>{nlp_assessment}</span></p>",
                    unsafe_allow_html=True,
                )
                findings = data.get('nlp_findings', [])
                sentiment_finding = None

                for finding in findings:
                    finding_text = str(finding).strip()
                    if "suspicious url structure score" in finding_text.lower():
                        continue
                    if "sentiment" in finding_text.lower():
                        sentiment_finding = finding_text
                        continue

                    color = "#ff4b4b" if "Urgent" in str(finding) or "Suspicious" in str(finding) else "#ccc"
                    st.markdown(
                        f"<p style='color: {color}; margin-bottom: 5px; font-size: 14px;'>• {finding}</p>",
                        unsafe_allow_html=True,
                    )

                # Intentionally suppressing explicit Sentiment display in NLP ANALYSIS tile.

        with col1:
            with st.container(border=True):
                st.markdown("🔗 **EXTRACTED URLs ANALYSIS**")
                url_summary = data.get('url_summary', {})
                url_score = float(url_summary.get('url_analyzer_risk_score', 0.0))
                url_assessment = url_summary.get('assessment', 'SAFE')
                url_color = "#ff4b4b" if url_assessment == "DANGER" else "#ffd43b" if url_assessment == "SUSPICIOUS" else "#00ff00"
                overall_classification = str(data.get('classification', data.get('risk_level', ''))).upper()
                is_dangerous_email = "DANGER" in overall_classification
                email_is_hard_flagged = (
                    data.get('risk_score', 0) > 50
                    or "DANGER" in overall_classification
                )

                st.markdown(
                    f"<p style='font-size: 12px; color: #ccc; margin-bottom: 2px;'>URL Analyzer Risk Score: <span style='font-weight:700; color:{url_color};'>{url_score:.2f}%</span></p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<p style='font-size: 12px; color: #ccc; margin-bottom: 8px;'>Assessment: <span style='font-weight:700; color:{url_color};'>{url_assessment}</span></p>",
                    unsafe_allow_html=True,
                )

                with st.container(height=181):
                    if not data['extracted_urls']:
                        st.markdown("<p style='color: #888; font-size: 14px;'>No URLs found in email.</p>", unsafe_allow_html=True)
                    else:
                        for i, url_obj in enumerate(data['extracted_urls']):
                            # If overall email is DANGER, all URLs are treated as DANGER.
                            effective_status = "DANGER" if is_dangerous_email else url_obj['status']
                            if effective_status == "DANGER":
                                badge_class = "badge-flagged"
                            elif effective_status == "SUSPICIOUS":
                                badge_class = "badge-suspicious"
                            else:
                                badge_class = "badge-safe"
                            status_text = effective_status
                            indiv_url_score = float(url_obj.get('url_risk_score', 0.0))
                            full_url = url_obj.get('full_url', url_obj['url'])
                            safe_display_url = html.escape(url_obj['url'])
                            # Break auto-link detection for DANGER while keeping visual text readable.
                            danger_plain_text = safe_display_url.replace("://", "://&#8203;").replace(".", ".&#8203;")

                            col_url, col_status = st.columns([3, 1])
                            with col_url:
                                if effective_status == "SAFE" and not email_is_hard_flagged:
                                    st.markdown(
                                        f"<a href='{full_url}' target='_blank' style='color: #00ff00; text-decoration: underline; word-break: break-all;'>{i+1}. {url_obj['url']}</a>",
                                        unsafe_allow_html=True
                                    )
                                elif effective_status == "DANGER" or email_is_hard_flagged or is_dangerous_email:
                                    st.markdown(
                                        f"<span style='color: #888; word-break: break-all;'>{i+1}. {danger_plain_text}</span>",
                                        unsafe_allow_html=True
                                    )
                                else:
                                    st.markdown(
                                        f"<span style='color: #888; text-decoration: line-through; word-break: break-all;'>{i+1}. {url_obj['url']}</span>",
                                        unsafe_allow_html=True
                                    )
                            with col_status:
                                st.markdown(
                                    f"<span class='{badge_class}' style='display: inline-block; margin-bottom: 3px;'>{status_text}</span><br><span style='color:#aaa; font-size:11px;'>{indiv_url_score:.2f}%</span>",
                                    unsafe_allow_html=True,
                                )

        with col2:
            with st.container(border=True):
                st.markdown("👁️ **VISION ANALYSIS**")
                vision_summary = data.get('vision_summary', {})
                avg_vision_risk = vision_summary.get('avg_vision_risk', 0)
                vision_assessment = vision_summary.get('assessment', 'SAFE')

                captured_items = [
                    obj for obj in data.get('extracted_urls', []) if obj.get('screenshot_path')
                ]

                if captured_items:
                    carousel_key = "vision_carousel_index"
                    if carousel_key not in st.session_state:
                        st.session_state[carousel_key] = 0

                    current_index = st.session_state[carousel_key]
                    if current_index >= len(captured_items):
                        current_index = len(captured_items) - 1
                    if current_index < 0:
                        current_index = 0
                    st.session_state[carousel_key] = current_index

                    current_item = captured_items[current_index]
                    risk_color = "#ff4b4b" if vision_assessment == "DANGER" else "#ffd43b" if vision_assessment == "SUSPICIOUS" else "#00ff00"
                    current_vision_score = float(current_item.get('vision_risk_score', avg_vision_risk))
                    current_vision_assessment = "DANGER" if current_vision_score > 50 else ("SUSPICIOUS" if current_vision_score >= 25 else "SAFE")

                    with st.container(height=373):
                        st.markdown(
                            f"<p style='font-size: 12px; color: {risk_color}; margin-bottom: 2px;'><em>MobileNetV2 Vision Risk Score: {avg_vision_risk:.2f}%</em></p>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f"<p style='font-size: 12px; color: #ccc; margin-bottom: 6px;'>Assessment: <span style='font-weight:700; color:{risk_color};'>{vision_assessment}</span> &nbsp; <span style='color: #888;'>({len(captured_items)} screenshots)</span></p>",
                            unsafe_allow_html=True,
                        )
                        nav_left, nav_center, nav_right = st.columns([1, 6, 1], vertical_alignment="center")
                        with nav_left:
                            prev_disabled = current_index <= 0
                            if st.button("◀", key="vision_prev", disabled=prev_disabled, use_container_width=True):
                                st.session_state[carousel_key] = max(0, current_index - 1)
                                st.rerun()
                        with nav_center:
                            st.image(
                                current_item['screenshot_path'],
                                caption=f"Screenshot {current_index + 1} of {len(captured_items)}",
                                width="content",
                            )
                            st.markdown(
                                f"<p style='font-size: 12px; color: #ccc; margin-top: 2px;'>Individual Vision Score: <span style='font-weight:700; color:{'#ff4b4b' if current_vision_assessment == 'DANGER' else '#ffd43b' if current_vision_assessment == 'SUSPICIOUS' else '#00ff00'};'>{current_vision_score:.2f}%</span> &nbsp; Assessment: <span style='font-weight:700;'>{current_vision_assessment}</span></p>",
                                unsafe_allow_html=True,
                            )
                        with nav_right:
                            next_disabled = current_index >= len(captured_items) - 1
                            if st.button("▶", key="vision_next", disabled=next_disabled, use_container_width=True):
                                st.session_state[carousel_key] = min(len(captured_items) - 1, current_index + 1)
                                st.rerun()
                else:
                    with st.container(height=430):
                        st.markdown("<p style='color: #888; font-size: 14px; text-align: center;'>No screenshot available</p>", unsafe_allow_html=True)

    st.write("<br>", unsafe_allow_html=True)
    if st.button("← Analyze Another Email", use_container_width=False):
        st.session_state.step = "input"
        st.rerun()