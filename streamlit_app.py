"""College Assistant - Streamlit UI for the RAG pipeline.

Pages: hero -> sign in -> app (left sidebar: Chat assistant, Upload documents).
Run:   run.bat      (or: .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py)
"""

import glob
import html
import os
import re
import time
import uuid
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

import auth
import rag_engine as rag
from ui_styles import CSS, HERO_SCRIPT, ROBOT

st.set_page_config(page_title="College Assistant", page_icon="🎓", layout="wide",
                   initial_sidebar_state="expanded")

UPLOAD_DIR = os.path.join(auth.DATA_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
DEFAULT_NAME = os.path.basename(rag.DEFAULT_PDF)
# "Continue with Google" button: runs the Firebase popup in the browser and returns an ID token
google_login = components.declare_component(
    "firebase_google_login", path=os.path.join(auth.BASE_DIR, "firebase_login"))

SUGGESTIONS = [
    "What is the minimum attendance required?",
    "Who gets a hall ticket?",
    "What is Priya Sharma's attendance?",
    "How many credits has Rahul Kumar completed?",
]


# ---------------------------------------------------------------- resources
@st.cache_resource(show_spinner="Loading the embedding model…")
def get_embedder():
    return rag.load_embedder()


@st.cache_resource(show_spinner="Indexing the documents…", max_entries=2)
def build_kb(signature):
    """signature: ((path, mtime, size), ...) - a new upload or delete rebuilds the index."""
    files = []
    for path, _, _ in signature:
        with open(path, "rb") as f:
            files.append((os.path.basename(path), f.read()))
    return rag.build_knowledge_base(get_embedder(), files)


def current_kb():
    paths = [rag.DEFAULT_PDF] + sorted(glob.glob(os.path.join(UPLOAD_DIR, "*.pdf")))
    return build_kb(tuple((p, os.path.getmtime(p), os.path.getsize(p)) for p in paths))


# -------------------------------------------------------------------- state
def new_chat():
    return {"id": uuid.uuid4().hex, "title": "New chat", "messages": []}


def init_state():
    ss = st.session_state
    ss.setdefault("view", "home")       # home | app  (app shows the sign-in page until logged in)
    ss.setdefault("page", "chat")       # chat | docs
    ss.setdefault("user", None)
    ss.setdefault("chat", new_chat())
    ss.setdefault("top_k", 3)
    ss.setdefault("uploader_key", 0)


def go(view, question=None):
    st.session_state.view = view
    if question:
        st.session_state.pending = question
        st.session_state.page = "chat"


def open_page(page):
    st.session_state.page = page


def start_new_chat():
    st.session_state.chat = new_chat()
    st.session_state.page = "chat"


def open_chat(chat_id):
    chat = auth.load_chat(st.session_state.user["id"], chat_id)
    if chat:
        st.session_state.chat = chat
        st.session_state.page = "chat"


def remove_chat(chat_id):
    auth.delete_chat(st.session_state.user["id"], chat_id)
    if st.session_state.chat["id"] == chat_id:
        st.session_state.chat = new_chat()


def log_in(user):
    st.session_state.user = user
    st.session_state.chat = new_chat()
    st.session_state.page = "chat"
    st.session_state.view = "app"


def log_out():
    st.session_state.user = None
    st.session_state.chat = new_chat()
    st.session_state.view = "home"


def esc(text):
    return html.escape(str(text))


BRAND = '<div class="ca-brand"><div class="ca-logo">c</div>College Assistant</div>'


# --------------------------------------------------------------------- hero
def render_home(kb):
    user = st.session_state.user
    model = rag.model_candidates()[0]
    st.html(
        f'<nav class="ca-nav">{BRAND}'
        '<a href="#metrics">Live metrics</a><a href="#how">How it works</a>'
        '<div class="ca-status"><i class="ca-dot"></i>index ready</div>'
        '</nav>'
    )

    left, right = st.columns([1.2, 0.8], gap="large", vertical_alignment="center")
    with left:
        words = [("Every", ""), ("college", ""), ("rule,", ""), ("answered", "em"), ("in", ""), ("seconds.", "")]
        headline = "".join(
            f'<span class="w {cls}" style="--i:{i}">{w}</span>' for i, (w, cls) in enumerate(words)
        )
        st.html(
            '<div class="ca-hero">'
            '<div class="ca-badge"><i class="ca-dot"></i>Retrieval-augmented · grounded in your documents</div>'
            f'<h1 class="ca-h1">{headline}</h1>'
            '<p class="ca-sub">Ask about <b>attendance, exams, credits or student records</b>. '
            'The assistant finds the matching passages in your college documents and answers '
            'only from them, with the sources shown under every reply.</p>'
            '</div>'
        )
        with st.container(key="hero_cta", horizontal=True, gap="small"):
            st.button("Open the assistant" if user else "Get started", type="primary",
                      icon=":material/arrow_forward:", icon_position="right", on_click=go, args=("app",))
            st.button("Try: minimum attendance?", on_click=go, args=("app", SUGGESTIONS[0]))
        note = (f"Signed in as {esc(user['email'])}." if user
                else "Sign in with Google or email. Your chats are saved to your account.")
        st.html(f'<p class="ca-note">{note}</p>')
    with right:
        st.html(ROBOT)

    metrics = [
        (len(kb.documents), "", "Documents indexed"),
        (len(kb.chunks), "", "Passages searchable"),
        (kb.dimension, "d", "Embedding dimensions"),
        (auth.count_answers(user["id"]) if user else 0, "", "Answers in your account"),
    ]
    st.html(
        '<div id="metrics" class="ca-metrics">'
        + "".join(
            f'<div class="ca-metric"><div class="n"><span data-count="{n}">{n}</span>'
            f'{f"<sup>{unit}</sup>" if unit else ""}</div><div class="l">{label}</div></div>'
            for n, unit, label in metrics
        )
        + "</div>"
    )

    telemetry = [
        ("embeddings", rag.EMBED_MODEL_NAME),
        ("vector store", "FAISS IndexFlatL2"),
        ("vectors", str(kb.index.ntotal)),
        ("dimension", str(kb.dimension)),
        ("chunking", f"{rag.CHUNK_SIZE} chars / {rag.CHUNK_OVERLAP} overlap"),
        ("llm", model),
        ("top-k", str(st.session_state.top_k)),
        ("grounding", "context-only answers"),
    ]
    items = "".join(f'<div class="ca-tele"><i></i><span>{esc(k)}</span>{esc(v)}</div>' for k, v in telemetry)
    st.html(f'<div class="ca-marquee" aria-hidden="true"><div class="ca-track">{items}{items}</div></div>')

    st.html(
        '<section id="how" class="ca-section">'
        '<div class="ca-eyebrow">How it works</div>'
        '<h2 class="ca-h2">Three steps between a question and a <em>grounded</em> answer.</h2>'
        '<div class="ca-steps">'
        '<div class="ca-step"><div class="k">01 · INDEX</div><h3>Read and embed the PDF</h3>'
        f'<p>Each document is split into {rag.CHUNK_SIZE}-character passages and turned into vectors with '
        f'<code>{rag.EMBED_MODEL_NAME}</code>.</p></div>'
        '<div class="ca-step"><div class="k">02 · RETRIEVE</div><h3>Find the closest passages</h3>'
        '<p>Your question is embedded the same way and <code>FAISS</code> returns the passages nearest to it.</p></div>'
        '<div class="ca-step"><div class="k">03 · ANSWER</div><h3>Answer from those passages only</h3>'
        f'<p><code>{esc(model)}</code> writes the reply from the retrieved text. If the answer is not there, it says so.</p></div>'
        '</div>'
        '<div class="ca-foot"><span>College Assistant · RAG demo</span>'
        '<span>The bundled PDF contains fictional sample data.</span></div>'
        '</section>'
    )
    st.html(HERO_SCRIPT, unsafe_allow_javascript=True)


# ------------------------------------------------------------------ sign in
def google_button():
    """Firebase Google sign-in. The browser returns a Firebase ID token, which is verified here."""
    if not auth.firebase_enabled():
        return
    result = google_login(config=auth.FIREBASE_CONFIG, key="google_login", default=None)
    if not result or result.get("n") == st.session_state.get("google_seen"):
        return
    st.session_state.google_seen = result.get("n")  # act on each popup result once
    if result.get("error"):
        st.session_state.auth_error = result["error"]
    elif result.get("token"):
        try:
            log_in(auth.verify_google_token(result["token"]))
            st.rerun()
        except ValueError as e:
            st.session_state.auth_error = str(e)


def render_auth():
    _, mid, _ = st.columns([1, 1.15, 1])
    with mid, st.container(key="auth_card"):
        st.html(
            f'<div class="ca-auth-head">{BRAND}'
            '<h1>Welcome to your <em>college</em> assistant</h1>'
            '<p>Sign in to chat with your college documents and keep your conversations.</p></div>'
        )
        google_button()
        if st.session_state.get("auth_error"):
            st.error(st.session_state.pop("auth_error"), icon=":material/error:")
        st.html('<div class="ca-or"><span>or use your email</span></div>')

        tab_login, tab_signup = st.tabs(["Log in", "Create account"])
        with tab_login, st.form("login_form", border=False):
            email = st.text_input("Email", placeholder="you@college.edu")
            password = st.text_input("Password", type="password", placeholder="Your password")
            if st.form_submit_button("Log in", type="primary", width="stretch"):
                try:
                    log_in(auth.verify_user(email, password))
                    st.rerun()
                except ValueError as e:
                    st.error(str(e), icon=":material/error:")
        with tab_signup, st.form("signup_form", border=False):
            name = st.text_input("Full name", placeholder="Your name")
            email = st.text_input("Email", placeholder="you@college.edu", key="signup_email")
            password = st.text_input("Password", type="password", placeholder="At least 8 characters",
                                     key="signup_password")
            confirm = st.text_input("Confirm password", type="password", placeholder="Repeat the password")
            if st.form_submit_button("Create account", type="primary", width="stretch"):
                try:
                    if password != confirm:
                        raise ValueError("The two passwords do not match.")
                    log_in(auth.create_user(name, email, password))
                    st.rerun()
                except ValueError as e:
                    st.error(str(e), icon=":material/error:")
        with st.container(key="auth_back"):
            st.button("Back to home", icon=":material/arrow_back:", type="tertiary", on_click=go, args=("home",))


# ------------------------------------------------------------------ sidebar
def render_sidebar():
    user, ss = st.session_state.user, st.session_state
    with st.sidebar:
        st.html(BRAND)
        with st.container(key="new_chat"):
            st.button("New chat", icon=":material/add:", type="primary", width="stretch", on_click=start_new_chat)

        on_chat, on_docs = ss.page == "chat", ss.page == "docs"
        with st.container(key="nav_chat_on" if on_chat else "nav_chat"):
            st.button("Chat assistant", icon=":material/chat:", width="stretch", on_click=open_page, args=("chat",))
        with st.container(key="nav_docs_on" if on_docs else "nav_docs"):
            st.button("Upload documents", icon=":material/upload_file:", width="stretch",
                      on_click=open_page, args=("docs",))

        chats = auth.list_chats(user["id"])
        if chats:
            st.html('<div class="ca-eyebrow ca-side-label">Recents</div>')
            for c in chats:
                active = on_chat and c["id"] == ss.chat["id"]
                title = c["title"] if len(c["title"]) <= 28 else c["title"][:27] + "…"
                with st.container(key=f"nav_c{c['id']}_on" if active else f"nav_c{c['id']}"):
                    st.button(title, key=f"open_{c['id']}", width="stretch", on_click=open_chat, args=(c["id"],))

        st.html(
            '<div class="ca-user"><div class="ca-avatar">' + esc(user["name"][:1].upper()) + '</div>'
            f'<div><b>{esc(user["name"])}</b><span>{esc(user["email"])}</span></div></div>'
        )
        with st.container(key="nav_foot"):
            st.button("Home page", icon=":material/home:", width="stretch", on_click=go, args=("home",))
            st.button("Log out", icon=":material/logout:", width="stretch", on_click=log_out)


# --------------------------------------------------------------------- chat
def ask(kb, question, history):
    """Retrieve + generate. Returns the assistant message dict."""
    started = time.perf_counter()
    hits = rag.retrieve(get_embedder(), kb, question, st.session_state.top_k)
    sources = [
        {"source": h.chunk.source, "number": h.chunk.number, "text": h.chunk.text, "score": h.score}
        for h in hits
    ]
    try:
        text, model = rag.generate_answer(rag.build_prompt(question, hits, history))
        return {"role": "assistant", "content": text, "model": model, "sources": sources,
                "seconds": time.perf_counter() - started}
    except RuntimeError as e:
        return {"role": "assistant", "content": f"I could not generate an answer. {e}", "error": True,
                "sources": sources, "seconds": time.perf_counter() - started}


def sources_html(sources):
    return "".join(
        '<div class="ca-src"><div class="ca-src-top">'
        f'<span class="ca-src-name">{esc(s["source"])}</span><span class="ca-src-num">· chunk {s["number"]}</span>'
        f'<span class="ca-src-score">{s["score"] * 100:.0f}% match</span></div>'
        f'<div class="ca-bar"><i style="width:{s["score"] * 100:.0f}%"></i></div>'
        f'<p>{esc(s["text"].strip())}</p></div>'
        for s in sources
    )


def render_message(msg):
    if msg["role"] == "user":
        st.html(f'<div class="ca-umsg"><div>{esc(msg["content"])}</div></div>')
        return
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        if msg.get("error"):
            st.error(msg["content"], icon=":material/error:")
            return
        st.markdown(msg["content"])
        st.caption(f"{msg['model']} · {msg['seconds']:.1f}s")
        with st.expander(f"Sources · {len(msg['sources'])} passages", icon=":material/menu_book:"):
            st.html(sources_html(msg["sources"]))


def render_chat(kb):
    st.html('<style>[data-testid="stMainBlockContainer"],[data-testid="stBottomBlockContainer"]'
            '{max-width:860px;}</style>')
    chat, user = st.session_state.chat, st.session_state.user
    pending = st.session_state.pop("pending", None)

    if chat["messages"]:
        with st.container(key="chat_head", horizontal=True, vertical_alignment="center"):
            st.html(f'<div class="ca-chat-title">{esc(chat["title"])}</div>')
            st.button("Delete", icon=":material/delete:", type="tertiary", on_click=remove_chat, args=(chat["id"],))
    elif not pending:
        hour = datetime.now().hour
        part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
        first = esc(user["name"].split()[0])
        st.html(
            '<div class="ca-greet"><div class="ca-logo">c</div>'
            f'<h1>Good {part}, <em>{first}</em></h1>'
            '<p>Ask anything about your college documents. Every answer comes with its sources.</p></div>'
        )

    # Suggested questions stay at the top of the conversation: visible on an empty chat,
    # and scrolled out of view (scroll up to reach them) once messages fill the page.
    with st.container(key="suggestions", horizontal=True, horizontal_alignment="center", gap="small"):
        for i, s in enumerate(SUGGESTIONS):
            st.button(s, key=f"sug_{i}", on_click=go, args=("app", s))

    for msg in chat["messages"]:
        render_message(msg)

    question = st.chat_input("Ask about attendance, exams, credits, students…") or pending
    if question:
        history = [(m["role"], m["content"]) for m in chat["messages"][-4:]]
        user_msg = {"role": "user", "content": question}
        render_message(user_msg)
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            with st.spinner("Searching the documents…"):
                reply = ask(kb, question, history)
        if not chat["messages"]:
            chat["title"] = question if len(question) <= 60 else question[:59] + "…"
        chat["messages"] += [user_msg, reply]
        auth.save_chat(user["id"], chat)
        st.rerun()


# ---------------------------------------------------------------- documents
def safe_pdf_name(name):
    stem = re.sub(r"[^A-Za-z0-9 ._()-]", "_", os.path.splitext(os.path.basename(name))[0]).strip(" .") or "document"
    name = stem[:80] + ".pdf"
    return "uploaded_" + name if name.lower() == DEFAULT_NAME.lower() else name


def save_uploads(uploads):
    """Saves readable PDFs into the knowledge base folder. Returns (saved, problems)."""
    saved, problems = [], []
    for up in uploads:
        data = up.getvalue()
        try:
            text, _ = rag.extract_text(data)
        except Exception as e:  # damaged or password-protected file
            problems.append(f"{up.name}: could not be read ({e})")
            continue
        if not text.strip():
            problems.append(f"{up.name}: no selectable text found (scanned PDFs need OCR first)")
            continue
        name = safe_pdf_name(up.name)
        with open(os.path.join(UPLOAD_DIR, name), "wb") as f:
            f.write(data)
        saved.append(name)
    return saved, problems


def delete_document(name):
    path = os.path.join(UPLOAD_DIR, os.path.basename(name))
    if os.path.isfile(path):
        os.remove(path)


def render_docs(kb):
    st.html('<style>[data-testid="stMainBlockContainer"]{max-width:980px;}</style>')
    st.html(
        '<div class="ca-dash-head"><div><div class="ca-eyebrow">Knowledge base</div>'
        '<h1>Upload <em>documents</em></h1></div></div>'
        '<p class="ca-page-sub">PDFs you add here are indexed and become searchable by the chat assistant '
        'for everyone who signs in.</p>'
    )
    kpis = [
        ("Documents indexed", len(kb.documents), ""),
        ("Pages", sum(d["pages"] for d in kb.documents.values()), ""),
        ("Passages searchable", len(kb.chunks), ""),
        ("Embedding dimensions", kb.dimension, rag.EMBED_MODEL_NAME),
    ]
    st.html(
        '<div class="ca-kpis">'
        + "".join(f'<div class="ca-kpi"><div class="l">{label}</div><div class="n">{value}</div>'
                  f'<div class="s">{esc(sub)}</div></div>' for label, value, sub in kpis)
        + "</div>"
    )

    with st.container(key="upload_card"):
        uploads = st.file_uploader("Add PDF documents", type="pdf", accept_multiple_files=True,
                                   key=f"uploader_{st.session_state.uploader_key}")
        if st.button("Add to knowledge base", type="primary", icon=":material/upload:", disabled=not uploads):
            saved, problems = save_uploads(uploads)
            st.session_state.upload_report = (saved, problems)
            st.session_state.uploader_key += 1
            st.rerun()
        saved, problems = st.session_state.pop("upload_report", ([], []))
        if saved:
            st.success("Indexed: " + ", ".join(saved), icon=":material/check_circle:")
        for p in problems:
            st.error(p, icon=":material/error:")

    with st.container(key="docs_card"):
        st.html('<div class="ca-card-title">Indexed documents</div>')
        for name, d in kb.documents.items():
            with st.container(key=f"doc_{abs(hash(name))}", horizontal=True, vertical_alignment="center"):
                st.html(
                    f'<div class="ca-doc"><b>{esc(name)}</b>'
                    f'<span>{d["pages"]} pg · {d["chunks"]} passages · {d["chars"]:,} chars</span></div>'
                )
                if name == DEFAULT_NAME:
                    st.html('<span class="ca-tag">bundled</span>', width="content")
                else:
                    st.button("Remove", key=f"del_{name}", icon=":material/delete:", type="tertiary",
                              on_click=delete_document, args=(name,))

    with st.container(key="settings_card"):
        st.html('<div class="ca-card-title">Retrieval</div>')
        max_k = min(8, len(kb.chunks))
        if max_k > 1:
            st.session_state.top_k = st.slider(
                "Passages given to the model per question", 1, max_k, min(st.session_state.top_k, max_k),
                help="More passages help questions that span several sections; fewer keep answers focused.")


# --------------------------------------------------------------------- main
init_state()
st.html(CSS)
kb = current_kb()

in_app = st.session_state.view != "home" and st.session_state.user
if not in_app:
    # the sidebar belongs to the signed-in app only; without this an empty panel stays behind
    st.html('<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],'
            '[data-testid="stExpandSidebarButton"]{display:none !important;}</style>')

if st.session_state.view == "home":
    render_home(kb)
elif not st.session_state.user:
    render_auth()
else:
    render_sidebar()
    if st.session_state.page == "docs":
        render_docs(kb)
    else:
        render_chat(kb)
