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
|---
