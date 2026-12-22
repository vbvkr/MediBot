# MediBot — RAG-Based Medical Chatbot

MediBot is a medical question-answering chatbot built with **LangChain** and **retrieval-augmented generation (RAG)**. Instead of relying on whatever a large language model happens to "remember", MediBot first retrieves relevant passages from a medical knowledge corpus stored in **Pinecone**, then asks the LLM to answer *only* from that retrieved context. The result is grounded, context-aware answers rather than unverified LLM output, served through a lightweight **Flask** web interface.

**Tech stack:** Python · LangChain · Pinecone · Flask · Hugging Face Sentence Transformers · Groq (Llama 3.1) · Docker · AWS (ECR + EC2) · GitHub Actions

---

## Features

- **Retrieval-augmented generation:** every answer is built from the top matching chunks of the medical corpus, not from the model's memory alone.
- **Grounded, concise responses:** the system prompt tells the model to answer only from the retrieved context, to keep answers to at most three sentences, and to say "I don't know" when the context doesn't cover the question.
- **Semantic search:** documents are embedded with `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional) and searched by cosine similarity in a Pinecone serverless index.
- **Fast inference:** uses Groq's `llama-3.1-8b-instant` model (temperature 0.3) for low-latency responses.
- **Web chat UI:** a simple Flask front end with an HTML/CSS/JS chat page.
- **Containerised and CI/CD-ready:** a Dockerfile plus a GitHub Actions workflow that builds the image, pushes it to Amazon ECR, and deploys it to an EC2 instance.

---

## How it works

```
                 ┌──────────────────── Indexing (one-time) ────────────────────┐
  Medical PDFs ──► PyMuPDF loader ──► Text splitter (500 chars, 20 overlap) ──►
                   HuggingFace embeddings (MiniLM-L6-v2) ──► Pinecone index
                 └─────────────────────────────────────────────────────────────┘

                 ┌──────────────────── Query (per message) ────────────────────┐
  User question ──► Embed ──► Pinecone similarity search (top-k = 3) ──►
                    Prompt (system prompt + retrieved context + question) ──►
                    Groq Llama 3.1 ──► Grounded answer ──► Flask UI
                 └─────────────────────────────────────────────────────────────┘
```

1. **Ingest:** PDFs in `data/` are loaded with `PyMuPDFLoader`, reduced to their page content and source metadata, and split into overlapping chunks.
2. **Embed and store:** each chunk is embedded and upserted into the `medical-chatbot` Pinecone index.
3. **Retrieve:** at query time, the user's question is embedded and the 3 most similar chunks are fetched.
4. **Generate:** LangChain's `create_stuff_documents_chain` and `create_retrieval_chain` pass the chunks and the question to the LLM, which returns a concise answer grounded in that context.

---

## Project structure

```
MediBot/
├── app.py                  # Flask app + RAG chain (retriever → prompt → LLM)
├── store_index.py          # Builds the Pinecone index from PDFs in data/
├── src/
│   ├── helper.py           # PDF loading, filtering, chunking, embeddings
│   └── prompt.py           # System prompt for grounded answering
├── templates/
│   └── frontpage.html      # Chat UI
├── static/
│   ├── script.js           # Front-end chat logic
│   └── styles.css          # Styling
├── research/
│   └── trials.ipynb        # Experimentation notebook
├── .github/workflows/
│   └── cicd.yaml           # Build → ECR → EC2 deployment pipeline
├── dockerfile
├── requirements.txt
└── setup.py
```

---

## Getting started

### Prerequisites

- Python 3.11+
- A [Pinecone](https://www.pinecone.io/) API key
- A [Groq](https://console.groq.com/) API key

### 1. Clone the repository

```bash
git clone https://github.com/vbvkr/MediBot.git
cd MediBot
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
PINECONE_API_KEY=your_pinecone_api_key
GROQ_API_KEY=your_groq_api_key
```

### 4. Add your medical corpus and build the index

Place your medical PDF(s) in a `data/` folder at the project root, then run:

```bash
python store_index.py
```

This creates the `medical-chatbot` Pinecone index (384 dimensions, cosine metric, AWS `us-east-1`) if it doesn't already exist.

> **Note:** to upload the chunks the first time, `push_records` must receive the text chunks, so change the last line of `store_index.py` to `push_records(index_name, embeddings, text_chunk)`. After the index is populated, call it without `text_chunk` so the documents aren't uploaded again.

### 5. Run the app

```bash
python app.py
```

Open **http://localhost:8080** in your browser and start asking questions.

---

## Running with Docker

```bash
docker build -t medibot .
docker run -p 8080:8080 \
  -e PINECONE_API_KEY=your_pinecone_api_key \
  -e GROQ_API_KEY=your_groq_api_key \
  medibot
```

---

## Deployment (CI/CD)

The GitHub Actions workflow in `.github/workflows/cicd.yaml` is triggered manually (**Actions → Deploy Application Docker Image to EC2 instance → Run workflow**). When run, it:

1. Builds the Docker image and pushes it to **Amazon ECR**.
2. On a self-hosted runner (EC2), pulls the latest image and runs it on port 8080.

Add these repository secrets to use it:

| Secret | Description |
| --- | --- |
| `AWS_ACCESS_KEY_ID` | IAM access key |
| `AWS_SECRET_ACCESS_KEY` | IAM secret key |
| `AWS_DEFAULT_REGION` | e.g. `us-east-1` |
| `ECR_REPO` | Name of the ECR repository |
| `PINECONE_API_KEY` | Pinecone API key |
| `GROQ_API_KEY` | Groq API key |

---

## API

| Method | Route | Body | Response |
| --- | --- | --- | --- |
| `GET` | `/` | — | Chat UI |
| `POST` | `/get` | `{"message": "What are the symptoms of anemia?"}` | `{"response": "..."}` |

---

## Disclaimer

MediBot is for **educational and informational purposes only**. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider about any medical condition.

---

## License

This project is licensed under the terms of the [LICENSE](LICENSE) file.
