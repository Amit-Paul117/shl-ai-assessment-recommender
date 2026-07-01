# SHL AI Assessment Recommendation System

An AI-powered recommendation system that helps recruiters identify the most suitable SHL assessments for different job roles using semantic search, hybrid retrieval, and Large Language Models (LLMs).

---

## Features

- Semantic search using Sentence Transformers
- FAISS-based vector similarity search
- BM25 keyword retrieval
- Hybrid ranking (Semantic + Keyword)
- AI-generated recommendations using Groq LLM
- Assessment comparison mode
- Conversation memory for follow-up queries
- Typo correction using Python's difflib
- REST API built with FastAPI
- Interactive API documentation using Swagger UI

---

## Tech Stack

- Python 3.13
- FastAPI
- FAISS
- Sentence Transformers
- Groq API
- BM25 (rank-bm25)
- BeautifulSoup
- NumPy

---

## Project Structure

```
SHL AI Assignment/
│
├── agent/
│   ├── recommender.py
│   ├── compare.py
│   └── conversation.py
│
├── app/
│   └── main.py
│
├── data/
│   └── catalog.json
│
├── embeddings/
│   ├── embedder.py
│   └── embeddings.pkl
│
├── llm/
│   └── groq_client.py
│
├── models/
│   └── schemas.py
│
├── retriever/
│   ├── build_index.py
│   ├── bm25_search.py
│   ├── faiss_index.py
│   └── shl.index
│
├── scraper/
│
├── utils/
│   └── query_corrector.py
│
├── requirements.txt
├── README.md
└── .env
```

---

## Installation

Clone the repository

```bash
git clone <repository-url>
```

Move into the project directory

```bash
cd SHL-AI-Assignment
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root.

```
GROQ_API_KEY=your_api_key_here
```

---

## Generate Embeddings

```bash
python embeddings/embedder.py
```

---

## Build FAISS Index

```bash
python retriever/build_index.py
```

---

## Run the AI Agent

```bash
python -m agent.recommender
```

Example:

```
python developer

compare python vs automata pro

data scientist

under 20 minutes

pyhon developer
```

---

## Run FastAPI

```bash
uvicorn app.main:app --reload
```

---

## API Documentation

After starting FastAPI, open:

```
http://127.0.0.1:8000/docs
```

Swagger UI provides interactive testing for all API endpoints.

---

## API Endpoints

### GET /

Returns a welcome message.

---

### GET /health

Returns application health status.

---

### POST /chat

Accepts a user query and returns AI-generated recommendations.

Example Request

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Python developer"
    }
  ]
}
```

---

## Example Features

### Recommendation

```
Python developer
```

Returns the most relevant SHL assessments along with AI-generated explanations.

---

### Comparison

```
compare python vs automata pro
```

Returns a side-by-side comparison of both assessments.

---

### Follow-up Queries

```
Python developer

under 20 minutes
```

Filters previous recommendations without performing a new search.

---

### Typo Correction

```
pyhon developer
```

Automatically corrects the query before retrieval.

---

## Architecture

```
User Query
      │
      ▼
Query Correction
      │
      ▼
FAISS Semantic Search
      │
      ▼
BM25 Keyword Search
      │
      ▼
Hybrid Ranking
      │
      ▼
Groq LLM
      │
      ▼
Final Recommendation
```

---

## Future Improvements

- Fuzzy matching using RapidFuzz
- Advanced conversation memory
- User authentication
- Docker deployment
- Cloud deployment
- Feedback-based ranking
- Multi-language support

---

## Author

Amit Paul

Computer Science Student
