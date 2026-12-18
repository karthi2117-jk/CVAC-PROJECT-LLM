import json
import os
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"
API_URL = "https://api.groq.com/openai/v1/chat/completions"

st.set_page_config(
    page_title="Groq AI Toolkit",
    page_icon="✨",
    layout="wide",
)


def apply_app_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --ink: #edf1ff;
            --muted: #9ba8c4;
            --violet: #8b7cff;
            --teal: #59dbc6;
            --panel: rgba(18, 27, 48, 0.78);
            --stroke: rgba(173, 190, 232, 0.14);
        }
        html, body, [class*="css"] {
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(900px circle at 88% 0%, rgba(101, 82, 205, 0.18), transparent 48%),
                radial-gradient(700px circle at 0% 40%, rgba(40, 174, 166, 0.08), transparent 48%),
                #0a1020;
        }
        [data-testid="stMain"], [data-testid="stHeader"] { background: transparent; }
        [data-testid="stHeader"] { border-bottom: 1px solid rgba(173, 190, 232, 0.08); }
        .block-container {
            max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;
            animation: fade-rise 520ms cubic-bezier(0.2, 0.7, 0.2, 1) both;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #121a30 0%, #0c1323 100%);
            border-right: 1px solid var(--stroke);
        }
        [data-testid="stSidebar"] > div:first-child { padding: 1.6rem 1.1rem; }
        .brand-lockup { display: flex; align-items: center; gap: 0.8rem; margin: 0.2rem 0 2rem; }
        .brand-symbol {
            display: grid; place-items: center; width: 2.7rem; height: 2.7rem;
            border-radius: 0.9rem; color: white; font-size: 1.35rem;
            background: linear-gradient(145deg, #9a7cff, #5f55d9 65%, #3b8caa);
            box-shadow: 0 8px 26px rgba(111, 92, 220, 0.34);
            animation: icon-float 5s ease-in-out infinite;
        }
        .brand-title { color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -0.02em; }
        .brand-subtitle { color: var(--muted); font-size: 0.62rem; letter-spacing: 0.13em; margin-top: 0.12rem; }
        .nav-label { color: #7887a5; font-size: 0.68rem; font-weight: 700; letter-spacing: 0.14em; margin: 0 0 0.45rem 0.2rem; }
        .workspace-kicker {
            display: flex; align-items: center; gap: 0.55rem; margin: 0 0 0.8rem;
            color: #aeb9d4; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.13em;
        }
        .pulse-dot {
            width: 0.45rem; height: 0.45rem; border-radius: 50%; background: var(--teal);
            box-shadow: 0 0 13px rgba(89, 219, 198, 0.72);
            animation: dot-pulse 2.2s ease-in-out infinite;
        }
        h1 { color: var(--ink); font-size: clamp(2rem, 4vw, 2.75rem); font-weight: 760; letter-spacing: -0.045em; }
        h2, h3 { color: #e4eaff; letter-spacing: -0.025em; }
        [data-testid="stCaptionContainer"] { color: var(--muted); }
        [data-testid="stWidgetLabel"] p { color: #d3dcf2; font-weight: 600; }
        [data-testid="stTextArea"] textarea, [data-testid="stTextInput"] input,
        [data-baseweb="select"] > div {
            color: var(--ink); background: rgba(15, 23, 41, 0.86);
            border: 1px solid var(--stroke); border-radius: 0.8rem;
        }
        [data-testid="stTextArea"] textarea:focus, [data-testid="stTextInput"] input:focus {
            border-color: rgba(139, 124, 255, 0.75); box-shadow: 0 0 0 1px rgba(139, 124, 255, 0.3);
        }
        [data-testid="stFileUploaderDropzone"] {
            background: rgba(17, 26, 46, 0.72); border: 1px dashed rgba(139, 124, 255, 0.48);
            border-radius: 1rem;
            transition: border-color 160ms ease, background 160ms ease;
        }
        [data-testid="stFileUploaderDropzone"]:hover {
            background: rgba(25, 34, 58, 0.86); border-color: rgba(139, 124, 255, 0.8);
        }
        [data-testid="stButton"] > button {
            min-height: 2.8rem; border-radius: 0.8rem; font-weight: 650;
            transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
        }
        [data-testid="stDownloadButton"] > button {
            min-height: 2.8rem; border-radius: 0.8rem; font-weight: 650;
            color: #e4eaff; background: rgba(18, 27, 48, 0.78);
            border: 1px solid var(--stroke);
            transition: transform 140ms ease, border-color 140ms ease;
        }
        [data-testid="stButton"] > button[kind="primary"] {
            color: white; border: 0;
            background: linear-gradient(110deg, #8068ed, #6558d9 58%, #397e9d);
            box-shadow: 0 8px 24px rgba(94, 78, 201, 0.22);
        }
        [data-testid="stButton"] > button:hover { transform: translateY(-1px); border-color: rgba(139, 124, 255, 0.7); }
        [data-testid="stMetric"] {
            padding: 1rem 1.1rem; background: var(--panel); border: 1px solid var(--stroke);
            border-radius: 1rem;
        }
        [data-testid="stMetricLabel"] { color: var(--muted); }
        [data-testid="stMetricValue"] { color: var(--ink); }
        [data-testid="stChatMessage"] {
            background: rgba(18, 27, 48, 0.7); border: 1px solid var(--stroke); border-radius: 1rem;
        }
        [data-testid="stAlert"] { border-radius: 0.9rem; }
        hr { border-color: var(--stroke); }
        @keyframes fade-rise {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes icon-float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-4px); }
        }
        @keyframes dot-pulse {
            0%, 100% { opacity: 0.72; box-shadow: 0 0 8px rgba(89, 219, 198, 0.4); }
            50% { opacity: 1; box-shadow: 0 0 15px rgba(89, 219, 198, 0.86); }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                scroll-behavior: auto !important;
                transition-duration: 0.01ms !important;
            }
        }
        @media (max-width: 700px) {
            .block-container { padding-top: 1.25rem; }
            .brand-lockup { margin-bottom: 1.2rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_api_key() -> str:
    """Return GROQ_API_KEY from environment/.env if set and non-placeholder."""
    key = (os.getenv("GROQ_API_KEY") or "").strip()
    if not key or key == "your_api_key_here":
        return ""
    return key


def extract_pdf_text(uploaded_file) -> tuple[str | None, str | None]:
    """Extract text from an uploaded PDF file. Returns (text, error_message)."""
    try:
        reader = PdfReader(BytesIO(uploaded_file.getvalue()))
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception:
                return None, "This PDF is encrypted and cannot be read without a password."

        pages_text = []
        for idx, page in enumerate(reader.pages, start=1):
            extracted = (page.extract_text() or "").strip()
            if extracted:
                pages_text.append(f"[Page {idx}]\n{extracted}")

        full_text = "\n\n".join(pages_text).strip()
        if not full_text:
            return None, "No extractable text was found in this PDF (it may be scanned or image-only)."
        return full_text, None
    except Exception as exc:
        return None, f"Failed to read PDF: {exc}"


def count_words(text: str) -> int:
    return len(text.split())


def format_chat_transcript(messages: list[dict[str, str]]) -> str:
    """Format chat history as a readable, downloadable plain-text transcript."""
    labels = {"user": "You", "assistant": "AI"}
    return "\n\n".join(
        f"{labels.get(message['role'], message['role'].title())}:\n{message['content']}"
        for message in messages
    )


def generate_groq_response(
    api_key: str,
    prompt: str,
    system_instruction: str | None = None,
    messages: list[dict[str, str]] | None = None,
) -> tuple[str | None, str | None]:
    """Call the Groq chat completions API. Returns (text, error_message)."""
    try:
        chat_messages = []
        if system_instruction:
            chat_messages.append({"role": "system", "content": system_instruction})
        if messages is None:
            chat_messages.append({"role": "user", "content": prompt})
        else:
            chat_messages.extend(messages)

        request = Request(
            API_URL,
            data=json.dumps(
                {"model": MODEL_NAME, "messages": chat_messages}
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "Groq-AI-Toolkit/1.0",
            },
            method="POST",
        )
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
        text = result["choices"][0]["message"]["content"].strip()
        if not text:
            return None, "The model returned an empty response."
        return text, None
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            error_message = json.loads(body)["error"]["message"]
        except (json.JSONDecodeError, KeyError, TypeError):
            error_message = body or str(exc.reason)
        if exc.code == 403 and "1010" in error_message:
            return (
                None,
                "Groq's Cloudflare protection blocked this client (error 1010). "
                "If this continues with the app's descriptive User-Agent, contact "
                "Groq support and include the 403/1010 error.",
            )
        return None, f"Groq API error ({exc.code}): {error_message}"
    except URLError as exc:
        return None, f"Unable to reach the Groq API: {exc.reason}"
    except (IndexError, KeyError, TypeError, AttributeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"Invalid response from the Groq API: {exc}"


def render_summariser(api_key: str) -> None:
    st.title("AI Text Summariser")
    st.caption("Paste text or upload a `.txt` / `.pdf` file and choose your preferred summary format.")

    source_mode = st.radio(
        "Input source",
        ["Paste Text", "Upload .txt / .pdf"],
        horizontal=True,
    )

    input_text = ""
    if source_mode == "Paste Text":
        input_text = st.text_area(
            "Source text",
            height=240,
            placeholder="Paste an article, report, notes, or any long text here...",
        )
    else:
        uploaded = st.file_uploader("Upload a .txt or .pdf file", type=["txt", "pdf"])
        if uploaded is not None:
            if uploaded.name.lower().endswith(".txt"):
                try:
                    input_text = uploaded.getvalue().decode("utf-8", errors="replace").strip()
                    if not input_text:
                        st.warning("The uploaded `.txt` file is empty.")
                except Exception as exc:
                    st.error(f"Could not read `.txt` file: {exc}")
            else:
                extracted, err = extract_pdf_text(uploaded)
                if err:
                    st.error(err)
                else:
                    input_text = extracted
                    with st.expander("Preview extracted PDF text", expanded=False):
                        st.write(input_text[:4000] + ("..." if len(input_text) > 4000 else ""))

    summary_format = st.selectbox(
        "Summary format",
        ["Bullet Points", "Short Paragraph", "Detailed Summary"],
    )

    if input_text.strip():
        word_total = count_words(input_text)
        reading_minutes = max(1, round(word_total / 200))
        st.caption(f"{word_total:,} words · about {reading_minutes} min read")

    if st.button("Generate Summary", type="primary", disabled=not api_key):
        if not input_text or not input_text.strip():
            st.warning("Please provide text or upload a readable `.txt` / `.pdf` file first.")
            return

        format_instructions = {
            "Bullet Points": "Summarize using clear, concise bullet points covering the core facts and takeaways.",
            "Short Paragraph": "Summarize in one tight, well-written paragraph (around 3-5 sentences).",
            "Detailed Summary": "Provide a structured, thorough summary with headings covering key arguments, details, and conclusions.",
        }

        prompt = (
            f"{format_instructions[summary_format]}\n"
            "Do not invent facts outside the source text.\n\n"
            f"SOURCE TEXT:\n{input_text}"
        )

        with st.spinner("Generating summary..."):
            summary, err = generate_groq_response(api_key=api_key, prompt=prompt)

        if err:
            st.error(err)
            return

        orig_words = count_words(input_text)
        summary_words = count_words(summary)

        st.subheader("Summary")
        st.markdown(summary)

        col1, col2, col3 = st.columns(3)
        col1.metric("Original Words", f"{orig_words:,}")
        col2.metric("Summary Words", f"{summary_words:,}")
        reduction = round((1 - summary_words / orig_words) * 100, 1) if orig_words else 0.0
        col3.metric("Reduction", f"{reduction}%")
        st.download_button(
            "Download summary",
            data=summary,
            file_name="summary.md",
            mime="text/markdown",
        )


def render_resume_analyser(api_key: str) -> None:
    st.title("AI Resume Analyser")
    st.caption("Upload a resume PDF and optionally paste a target Job Description for ATS & gap analysis.")

    resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    job_description = st.text_area(
        "Target Job Description (optional)",
        height=180,
        placeholder="Paste the job posting here to compare skills, keywords, and alignment...",
    )

    if st.button("Analyse Resume", type="primary", disabled=not api_key):
        if resume_file is None:
            st.warning("Please upload a resume in PDF format first.")
            return

        resume_text, err = extract_pdf_text(resume_file)
        if err:
            st.error(err)
            return

        jd_section = (
            f"TARGET JOB DESCRIPTION:\n{job_description.strip()}"
            if job_description and job_description.strip()
            else "TARGET JOB DESCRIPTION: Not provided (evaluate general ATS readiness and role alignment)."
        )

        prompt = f"""You are an experienced technical recruiter and ATS evaluator.
Analyse the resume below and respond in clean Markdown with these exact sections:
1. **Overall & ATS Compatibility Score**: X / 100 — followed by a 2-3 sentence rationale.
2. **Key Strengths**: Bullet points of strongest skills, impact, and formatting signals.
3. **Missing Skills or Keywords**: Bullet points of gaps (explicitly compared to the job description if provided).
4. **Actionable Improvements**: Concrete, prioritized edits (including stronger bullet-point rewrites where helpful).

{jd_section}

RESUME TEXT:
{resume_text}
"""
        with st.spinner("Analysing resume..."):
            analysis, api_err = generate_groq_response(api_key=api_key, prompt=prompt)

        if api_err:
            st.error(api_err)
            return

        st.subheader("Analysis Report")
        st.markdown(analysis)
        st.download_button(
            "Download analysis",
            data=analysis,
            file_name="resume-analysis.md",
            mime="text/markdown",
        )


def render_pdf_chatbot(api_key: str) -> None:
    st.title("AI PDF Chatbot")
    st.caption("Upload a PDF document and ask questions grounded strictly in its contents.")

    col_upload, col_action = st.columns([4, 1])
    with col_upload:
        pdf_file = st.file_uploader("Upload PDF Document", type=["pdf"], key="chat_pdf_uploader")
    with col_action:
        st.write("")
        st.write("")
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_messages = []
            st.rerun()

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    if "pdf_doc_name" not in st.session_state:
        st.session_state.pdf_doc_name = None
    if "pdf_doc_text" not in st.session_state:
        st.session_state.pdf_doc_text = ""

    if pdf_file is not None:
        doc_signature = f"{pdf_file.name}:{pdf_file.size}"
        if st.session_state.pdf_doc_name != doc_signature:
            extracted, err = extract_pdf_text(pdf_file)
            if err:
                st.error(err)
                st.session_state.pdf_doc_name = None
                st.session_state.pdf_doc_text = ""
            else:
                st.session_state.pdf_doc_name = doc_signature
                st.session_state.pdf_doc_text = extracted
                st.session_state.chat_messages = []
                st.success(f"Loaded **{pdf_file.name}** ({count_words(extracted):,} words).")

    pdf_text = st.session_state.pdf_doc_text
    if not pdf_text:
        st.info("Upload a readable PDF above to start chatting.")
        return

    st.caption(f"Document ready · {count_words(pdf_text):,} words")
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if st.session_state.chat_messages:
        st.download_button(
            "Download chat transcript",
            data=format_chat_transcript(st.session_state.chat_messages),
            file_name="pdf-chat-transcript.txt",
            mime="text/plain",
        )

    user_question = st.chat_input("Ask a question about the uploaded PDF...", disabled=not api_key)
    if user_question:
        question = user_question.strip()
        if not question:
            return

        st.session_state.chat_messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        system_instruction = (
            "You are a strict document Q&A assistant. Answer ONLY using facts explicitly "
            "present in the provided PDF content. If the answer is not in the PDF, reply "
            "clearly that the document does not contain that information. Do not use outside knowledge."
        )

        # Build multi-turn conversation messages with PDF context.
        messages = [
            {
                "role": "user",
                "content": (
                    f"PDF DOCUMENT CONTENT:\n{pdf_text}\n\n"
                    "Acknowledge you will answer strictly from this document."
                ),
            },
            {
                "role": "assistant",
                "content": "Understood. I will answer strictly based on the provided PDF.",
            },
        ]

        for msg in st.session_state.chat_messages:
            messages.append({"role": msg["role"], "content": msg["content"]})

        with st.chat_message("assistant"):
            with st.spinner("Searching PDF..."):
                answer, err = generate_groq_response(
                    api_key=api_key,
                    prompt=question,
                    system_instruction=system_instruction,
                    messages=messages,
                )
            if err:
                st.error(err)
                return
            st.markdown(answer)

        st.session_state.chat_messages.append({"role": "assistant", "content": answer})


def main() -> None:
    apply_app_theme()
    st.sidebar.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-symbol">✦</div>
            <div>
                <div class="brand-title">AI Studio</div>
                <div class="brand-subtitle">TOOLS FOR YOUR NEXT IDEA</div>
            </div>
        </div>
        <div class="nav-label">YOUR WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )
    tool = st.sidebar.radio(
        "Choose a tool",
        ["AI Text Summariser", "AI Resume Analyser", "AI PDF Chatbot"],
    )

    st.markdown(
        '<div class="workspace-kicker"><span class="pulse-dot"></span> GROQ AI STUDIO <span>·</span> YOUR PERSONAL WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    api_key = get_api_key()
    if not api_key:
        st.warning(
            "Missing or placeholder `GROQ_API_KEY`. Add your real Groq API key to `.env` "
            "(`GROQ_API_KEY=your_key`) and restart Streamlit."
        )

    st.sidebar.divider()
    st.sidebar.caption(f"Model: `{MODEL_NAME}`")

    if tool == "AI Text Summariser":
        render_summariser(api_key)
    elif tool == "AI Resume Analyser":
        render_resume_analyser(api_key)
    else:
        render_pdf_chatbot(api_key)


if __name__ == "__main__":
    main()