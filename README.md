# DocQuery - Document-Based Question Answering System

## Overview

DocQuery is a Retrieval-Augmented Generation (RAG) application that enables users to upload documents and interact with their content using natural language queries.

The application processes uploaded documents, converts their content into vector embeddings, and retrieves relevant information to generate context-aware responses using a Large Language Model (LLM).

DocQuery also provides document summarization, allowing users to understand the key information in an uploaded document without manually reading the entire file.

## Features

- **Document Upload:** Upload PDF and TXT documents.
- **Document Processing:** Extract text and split it into smaller chunks for efficient retrieval.
- **Vector Embeddings:** Convert document chunks into numerical representations using FastEmbed.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Context-Aware Question Answering:** Generate answers based on relevant document content.
- **Automatic Document Summary:** Generate a summary after document processing.
- **Conversational Interface:** Interact with the application through a Streamlit-based chat interface.
- **General Chat:** Support general conversations using the configured Groq language model.
- **Conversation History:** Maintain recent conversation context during interactions.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| LLM Provider | Groq API |
| Vector Database | ChromaDB |
| Embedding Model | FastEmbed |
| Embedding Model Name | BAAI/bge-small-en-v1.5 |
| Document Processing | PDF and TXT text extraction |

## Project Structure

```text
DocQuery-RAG/
│
├── app.py
├── theme.py
├── config.toml
├── requirements.txt
├── .env.example
├── .gitignore
│
└── .streamlit/
    └── config.toml
```

## Prerequisites

Before running the application, ensure that you have:

- Python 3.10 or later
- pip package manager
- A Groq API key

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/R-R-Anitha/DocQuery-RAG.git
```

### 2. Navigate to the Project Directory

```bash
cd DocQuery-RAG
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows:**

```powershell
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure the API Key

Create a `.env` file in the project root directory and add your Groq API key using the environment variable name expected by `app.py`.

Example:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not upload your `.env` file or expose your API key in the repository.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## How It Works

1. **Upload:** The user uploads a PDF or TXT document.
2. **Text Extraction:** The application extracts text from the uploaded document.
3. **Text Chunking:** Extracted text is divided into smaller chunks.
4. **Embedding Generation:** FastEmbed converts the text chunks into vector embeddings.
5. **Vector Storage:** ChromaDB stores the generated embeddings.
6. **Similarity Search:** When the user asks a question, relevant document chunks are retrieved.
7. **Response Generation:** The retrieved context is passed to the Groq language model to generate a relevant response.
8. **Document Summarization:** The application generates an automatic summary of the processed document.

## Use Cases

- Understanding lengthy PDF documents.
- Extracting important information from text files.
- Asking questions about uploaded study materials.
- Summarizing documents.
- Exploring document content through natural language conversations.

## Security

- Store API keys in environment variables.
- Keep `.env` files excluded from version control.
- Never commit private credentials or sensitive configuration values.

## Future Enhancements

- Support for additional document formats.
- Improved document retrieval and ranking.
- Multi-document question answering.
- Enhanced conversation management.
- Deployment for public access.

## Author

Developed as an AI/LLM application project to explore Retrieval-Augmented Generation, vector databases, document processing, and Large Language Model integration.
