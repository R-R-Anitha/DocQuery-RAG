
import os
import hashlib
import uuid
from io import BytesIO

import streamlit as st
import chromadb
from groq import Groq
from pypdf import PdfReader
from fastembed import TextEmbedding


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="DocQuery | AI Assistant",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    .block-container {
        max-width: 850px !important;
        padding: 2rem 1.5rem 7rem 1.5rem;
        margin: auto;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .main-title {
        text-align: center;
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: #888888;
        font-size: 15px;
        margin-bottom: 30px;
    }

    [data-testid="stChatMessage"] {
        padding: 18px 20px;
        border-radius: 16px;
        margin-bottom: 15px;
        line-height: 1.8;
        font-size: 16px;
    }

    [data-testid="stChatMessageContent"] {
        line-height: 1.8;
    }

    [data-testid="stChatInput"] {
        max-width: 850px;
        margin: auto;
    }

    [data-testid="stChatInput"] textarea {
        font-size: 16px !important;
        line-height: 1.6 !important;
    }

    [data-testid="stSidebar"] {
        min-width: 270px;
    }

    .stButton button {
        border-radius: 10px;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 0.8rem 6rem 0.8rem;
        }

        .main-title {
            font-size: 26px;
        }
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# CONFIGURATION
# =========================================================

DEFAULT_MODEL = "openai/gpt-oss-20b"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 4
MAX_HISTORY_MESSAGES = 10


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "messages": [],
    "document_loaded": False,
    "document_name": None,
    "document_hash": None,
    "collection": None,
    "document_summary": None,
    "document_chunks": 0,
    "chroma_client": chromadb.EphemeralClient(),
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# API KEY
# =========================================================

def get_saved_api_key():

    key = os.getenv("GROQ_API_KEY", "")

    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            key = ""

    return key


# =========================================================
# EMBEDDING MODEL
# =========================================================

@st.cache_resource
def load_embedding_model():

    return TextEmbedding(
        model_name=EMBEDDING_MODEL
    )


# =========================================================
# GROQ CLIENT
# =========================================================

def create_groq_client(api_key):

    return Groq(api_key=api_key)


# =========================================================
# TEXT EXTRACTION
# =========================================================

def extract_text(uploaded_file):

    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):

        reader = PdfReader(
            BytesIO(uploaded_file.getvalue())
        )

        pages = []

        for page_number, page in enumerate(
            reader.pages, start=1
        ):

            page_text = page.extract_text() or ""

            if page_text.strip():

                pages.append(
                    f"[Page {page_number}]\n{page_text}"
                )

        return "\n\n".join(pages)

    elif filename.endswith(".txt"):

        raw_data = uploaded_file.getvalue()

        try:
            return raw_data.decode("utf-8")

        except UnicodeDecodeError:
            return raw_data.decode("latin-1")

    raise ValueError(
        "Only PDF and TXT files are supported."
    )


# =========================================================
# TEXT CHUNKING
# =========================================================

def split_text(text):

    text = text.strip()

    if not text:
        return []

    chunks = []

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


# =========================================================
# DOCUMENT SUMMARY
# =========================================================

def generate_document_summary(
    client,
    model,
    document_text
):

    # Keep the summary request within a practical context size.
    # Large documents are represented by text from across
    # the document rather than only the beginning.

    max_characters = 40000

    if len(document_text) > max_characters:

        section_size = max_characters // 4

        document_text = (
            document_text[:section_size]
            + "\n\n[Middle section]\n\n"
            + document_text[
                len(document_text)//2 - section_size//2:
                len(document_text)//2 + section_size//2
            ]
            + "\n\n[Final section]\n\n"
            + document_text[-section_size:]
        )

    prompt = f"""
Read the following document and create a useful summary.

Your response must contain these sections:

## Document Overview
Explain what the document is about.

## Main Topics
List the important topics discussed.

## Key Points
Explain the most important information.

## Important Terms
Mention important technical terms and their meanings,
if applicable.

## Conclusion
Give a short overall conclusion.

Instructions:
- Use only information available in the document.
- Do not invent facts.
- Use clear and simple language.
- Make the summary useful for a student.
- If information is missing, do not make it up.

DOCUMENT:

{document_text}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are DocQuery, an AI document "
                    "analysis assistant. Read documents "
                    "carefully and produce accurate summaries."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=3000
    )

    return response.choices[0].message.content


# =========================================================
# CREATE DOCUMENT INDEX
# =========================================================

def create_document_index(uploaded_file):

    document_text = extract_text(uploaded_file)

    if not document_text.strip():
        raise ValueError(
            "No readable text found in this document."
        )

    chunks = split_text(document_text)

    if not chunks:
        raise ValueError(
            "Unable to create document chunks."
        )

    embedding_model = load_embedding_model()

    embeddings = list(
        embedding_model.embed(chunks)
    )

    embedding_vectors = [
        embedding.tolist()
        for embedding in embeddings
    ]

    client = st.session_state.chroma_client

    if st.session_state.collection is not None:

        try:
            client.delete_collection("docquery")
        except Exception:
            pass

    collection = client.create_collection(
        name="docquery",
        metadata={"hnsw:space": "cosine"}
    )

    ids = [
        str(uuid.uuid4())
        for _ in chunks
    ]

    metadatas = [
        {
            "source": uploaded_file.name,
            "chunk": index + 1
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embedding_vectors,
        metadatas=metadatas
    )

    st.session_state.collection = collection
    st.session_state.document_loaded = True
    st.session_state.document_name = uploaded_file.name

    st.session_state.document_hash = hashlib.md5(
        uploaded_file.getvalue()
    ).hexdigest()

    st.session_state.document_chunks = len(chunks)

    return document_text, len(chunks)


# =========================================================
# DOCUMENT RETRIEVAL
# =========================================================

def retrieve_documents(question):

    collection = st.session_state.collection

    embedding_model = load_embedding_model()

    query_embedding = list(
        embedding_model.embed([question])
    )[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(
            TOP_K,
            collection.count()
        ),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results.get(
        "documents", [[]]
    )[0]

    metadatas = results.get(
        "metadatas", [[]]
    )[0]

    retrieved = []

    for document, metadata in zip(
        documents, metadatas
    ):

        retrieved.append({
            "text": document,
            "source": metadata.get(
                "source", "Document"
            ),
            "chunk": metadata.get(
                "chunk", ""
            )
        })

    return retrieved


# =========================================================
# GENERAL CHAT
# =========================================================

def generate_general_answer(
    client,
    model,
    question
):

    messages = [
        {
            "role": "system",
            "content": (
                "You are DocQuery, a helpful AI assistant. "
                "Answer questions clearly and accurately. "
                "Use simple explanations when appropriate. "
                "If you do not know something, say so honestly."
            )
        }
    ]

    history = st.session_state.messages[
        -MAX_HISTORY_MESSAGES:
    ]

    # The current question is already in session history.
    # Exclude it here because it is added separately below.

    for message in history[:-1]:

        if message["role"] in [
            "user", "assistant"
        ]:

            messages.append({
                "role": message["role"],
                "content": message["content"]
            })

    messages.append({
        "role": "user",
        "content": question
    })

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.3,
        max_tokens=2048
    )

    return response.choices[0].message.content


# =========================================================
# DOCUMENT QUESTION ANSWERING
# =========================================================

def generate_document_answer(
    client,
    model,
    question
):

    retrieved = retrieve_documents(question)

    if not retrieved:

        return (
            "I could not find relevant information "
            "in the uploaded document."
        ), []

    context_parts = []

    for index, item in enumerate(
        retrieved, start=1
    ):

        context_parts.append(
            f"[Source {index}: {item['source']}, "
            f"Chunk {item['chunk']}]\n"
            f"{item['text']}"
        )

    context = "\n\n".join(context_parts)

    system_prompt = """
You are DocQuery, a document question-answering assistant.

Answer questions using the uploaded document context.

Rules:
1. Use the document as your primary source.
2. Do not invent information.
3. If the answer is unavailable, say:
   "I could not find this information in the uploaded document."
4. Explain answers clearly.
5. Mention relevant sources when possible.
6. Use conversation history to understand follow-up questions.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    history = st.session_state.messages[
        -MAX_HISTORY_MESSAGES:
    ]

    for message in history[:-1]:

        if message["role"] in [
            "user", "assistant"
        ]:

            messages.append({
                "role": message["role"],
                "content": message["content"]
            })

    messages.append({
        "role": "user",
        "content": (
            f"DOCUMENT CONTEXT:\n{context}\n\n"
            f"USER QUESTION:\n{question}"
        )
    })

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        max_tokens=2048
    )

    answer = response.choices[0].message.content

    return answer, retrieved


# =========================================================
# DISPLAY SOURCES
# =========================================================

def display_sources(sources):

    if sources:

        with st.expander("View document sources"):

            for source in sources:

                st.markdown(
                    f"**{source['source']}** "
                    f"— Chunk {source['chunk']}"
                )

                st.caption(
                    source["text"][:500]
                )


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.title("DocQuery")

    st.caption("Your AI document assistant")

    st.divider()

    st.subheader("API Configuration")

    saved_key = get_saved_api_key()

    api_key = st.text_input(
        "Groq API Key",
        value=saved_key,
        type="password",
        placeholder="Enter your Groq API key"
    )

    model = st.text_input(
        "Groq Model",
        value=DEFAULT_MODEL
    )

    st.divider()

    st.subheader("Chat Mode")

    chat_mode = st.radio(
        "Choose how you want to chat",
        [
            "General Chat",
            "Ask Documents"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.subheader("Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF or TXT file",
        type=["pdf", "txt"]
    )

    if uploaded_file is not None:

        current_hash = hashlib.md5(
            uploaded_file.getvalue()
        ).hexdigest()

        if current_hash != st.session_state.document_hash:

            st.info(
                f"Selected: {uploaded_file.name}"
            )

            if st.button(
                "Process Document",
                use_container_width=True
            ):

                if not api_key.strip():

                    st.error(
                        "Enter your Groq API key first."
                    )

                else:

                    try:

                        client = create_groq_client(
                            api_key
                        )

                        with st.spinner(
                            "Reading and processing document..."
                        ):

                            document_text, chunk_count = (
                                create_document_index(
                                    uploaded_file
                                )
                            )

                        with st.spinner(
                            "AI is analysing your document "
                            "and generating the summary..."
                        ):

                            summary = generate_document_summary(
                                client,
                                model,
                                document_text
                            )

                        st.session_state.document_summary = summary

                        st.session_state.messages = []

                        st.success(
                            "Document processed and summary generated!"
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Processing failed: {error}"
                        )

    if st.session_state.document_loaded:

        st.success(
            f"Loaded: {st.session_state.document_name}"
        )

        st.caption(
            f"{st.session_state.document_chunks} chunks indexed"
        )

    else:

        st.info("No document processed yet.")

    st.divider()

    if st.button(
        "New Chat",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.rerun()

    if st.button(
        "Clear Document",
        use_container_width=True
    ):

        try:

            st.session_state.chroma_client.delete_collection(
                "docquery"
            )

        except Exception:
            pass

        st.session_state.collection = None
        st.session_state.document_loaded = False
        st.session_state.document_name = None
        st.session_state.document_hash = None
        st.session_state.document_summary = None
        st.session_state.document_chunks = 0
        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.caption("DocQuery | RAG Assistant")


# =========================================================
# MAIN INTERFACE
# =========================================================

st.markdown(
    '<div class="main-title">DocQuery</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Ask questions, explore documents, and get clear answers.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# AUTOMATIC DOCUMENT SUMMARY
# =========================================================

if st.session_state.document_loaded:

    if st.session_state.document_summary:

        st.subheader("Document Overview")

        st.markdown(
            f"**File:** {st.session_state.document_name}"
        )

        st.markdown(
            st.session_state.document_summary
        )

        st.divider()

    else:

        st.info(
            "Your document is processed. "
            "Upload it again using Process Document "
            "to generate its AI summary."
        )


# =========================================================
# WELCOME MESSAGE
# =========================================================

if not st.session_state.messages:

    if not st.session_state.document_loaded:

        st.markdown(
            "### How can I help you today?"
        )

        st.caption(
            "Ask a general question or upload a document "
            "to explore its contents."
        )

    else:

        st.markdown(
            "### Your document is ready!"
        )

        st.caption(
            "Ask any question about the uploaded document."
        )


# =========================================================
# DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            display_sources(
                message["sources"]
            )


# =========================================================
# CHAT INPUT
# =========================================================

question = st.chat_input(
    "Message DocQuery..."
)


# =========================================================
# PROCESS USER QUESTION
# =========================================================

if question:

    if not api_key.strip():

        st.error(
            "Please enter your Groq API key in the sidebar."
        )

        st.stop()

    if chat_mode == "Ask Documents":

        if not st.session_state.document_loaded:

            st.warning(
                "Please upload and process a document first."
            )

            st.stop()

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                client = create_groq_client(
                    api_key
                )

                if chat_mode == "General Chat":

                    answer = generate_general_answer(
                        client,
                        model,
                        question
                    )

                    sources = []

                else:

                    answer, sources = generate_document_answer(
                        client,
                        model,
                        question
                    )

                st.markdown(answer)

                display_sources(sources)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:

                error_message = (
                    f"Something went wrong: {str(error)}"
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
