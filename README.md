# ⚡ S3 On-Prem AI Assistant - Speed Optimized

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1%2B-green.svg)](https://python.langchain.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.29%2B-red)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.108%2B-teal)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Offline AI](https://img.shields.io/badge/Offline-AI-important.svg)](https://ollama.com/)
[![PHI3 Powered](https://img.shields.io/badge/LLM-PHI3_Mini-ff69b4.svg)](https://ollama.com/library/phi3)
[![Performance](https://img.shields.io/badge/Performance-15--60x_Faster-brightgreen.svg)](#performance-improvements)

A **lightning-fast**, fully offline-capable AI assistant for answering operational, admin, and troubleshooting questions for on-premises S3-compatible platforms. **15-60x faster** than typical implementations with advanced caching and optimization.

## ☕ Support Me

If you find this project helpful, you can support me here:

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-yellow?style=for-the-badge&logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/hendrawan)


## 🏢 Supported Platforms

- 📦 **Cloudian HyperStore**
- 🧊 **Huawei OceanStor** 
- ⚡ **Pure FlashBlade**
- 🏢 **IBM Cloud Object Storage**
- 🐳 **MinIO**
- 🌐 **Dell ECS**
- 📊 **NetApp StorageGRID**
- And more S3-compatible storage systems

## ⚡ Key Features

- 🚀 **Lightning Fast**: Subsecond responses with multi-tier caching
- 🧠 **Smart Search**: Vector + pre-indexed + fallback search
- 📱 **Multi-Interface**: CLI, Web UI, and REST API
- 🔒 **Fully Offline**: No cloud dependency, runs entirely on-premises
- 📊 **Performance Monitoring**: Built-in timing and metrics
- 🎯 **Intelligent Fallbacks**: Progressive search strategy
- 💾 **Response Caching**: Instant answers for repeated queries
- 🔍 **Document Types**: PDF, TXT, JSON, MD support

## 🚀 Performance Improvements

| Query Type | Before | After | Improvement |
|-----------|--------|--------|-------------|
| **Cached queries** | 3-5s | 0.01s | **300-500x faster** |
| **Bucket dept queries** | 5-10s | 0.1-0.5s | **20-100x faster** |
| **Vector search** | 5-15s | 1-3s | **5-10x faster** |
| **Model loading** | 5-10s | 2-5s | **2-3x faster** |

**Overall: 15-60x faster responses!** 🚀

---

## 📁 Project Structure (Visual)

```bash
s3_onprem_ai_assistant/
├── 🔧 Core Files
│   ├── config.py               # Optimized settings
│   ├── model_cache.py          # Model caching system
│   ├── response_cache.py       # Response caching
│   ├── bucket_index.py         # Fast bucket search
│   └── utils.py                # Optimized utilities
├── 🏗️ Build & Processing
│   └── build_embeddings_all.py # Optimized embedding builder
├── 🖥️ User Interfaces
│   ├── s3ai_query.py           # Ultra-fast CLI
│   ├── api.py                  # Lightning-fast API
│   └── streamlit_ui.py         # Ultra-fast Web UI
├── 📄 Documentation
│   └── docs/                   # Place your files here
│       ├── *.pdf               # Admin guides
│       ├── *.json              # Metadata files
│       ├── *.txt               # Text documents
│       └── *.md                # Markdown files
└── 🗂️ Auto-generated
    ├── cache/                  # Response cache
    ├── s3_all_docs/           # Vector store
    └── s3_all_chunks.jsonl    # Document chunks
```

---

## 🔧 Requirements

- **Python**: 3.8+ (Recommended: 3.9-3.11)
- **RAM**: Minimum 8GB (Recommended: 16GB+)
- **Storage**: 5GB+ for models and cache
- **Ollama**: For local LLM inference

---

## 🚀 Quick Start

### 1️⃣ Clone and Setup

```bash
git clone https://github.com/hndrwn-dk/s3-onprem-ai-assistant.git
cd s3-onprem-ai-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Install Ollama + Fast Model

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull the optimized model (much faster than mistral)
ollama pull phi3:mini
```

### 3️⃣ Prepare Your Documents

```bash
# Place or upload your files in docs/
docs/
├── cloudian_admin_guide.pdf
├── minio_operations_manual.pdf
├── sample_bucket_metadata_converted.txt
└── other_documents...
```

### 4️⃣ Build Optimized Index

```bash
# Build vector embeddings with optimization
python build_embeddings_all.py
```

### 5️⃣ Start Querying!

```bash
# Unified CLI (same engine as API and web UI)
python s3ai_query.py "show all buckets under dept: engineering"
python s3ai_query.py --mode fast_text "how to purge a bucket"

# Chat UI
streamlit run streamlit_ui.py

# REST API
python api.py
# Visit: http://localhost:8000/docs
```

---

## Hybrid LLM providers

Ollama remains the default so the assistant still runs fully offline. Optional cloud providers are selected with `LLM_PROVIDER` or the Settings sidebar. Copy [`.env.example`](.env.example) to `.env` and fill keys locally. **Never commit API keys.**

| Provider | `LLM_PROVIDER` | Required env |
|----------|----------------|--------------|
| Ollama (default) | `ollama` | `OLLAMA_HOST` (optional) |
| OpenAI | `openai` | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| Azure OpenAI | `azure` | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT` |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` |
| Groq | `groq` | `GROQ_API_KEY`, `GROQ_MODEL` |
| Compatible endpoint | `openai_compat` | `OPENAI_COMPAT_BASE_URL`, `OPENAI_COMPAT_API_KEY`, `OPENAI_COMPAT_MODEL` |

The web UI can override provider, model, and key for the current session only. Keys typed in the UI are not written to disk.

Search modes: `auto` (cache, bucket metadata, hybrid retrieve), `bucket`, `vector`, `fast_text`.

---

---

## 🧠 Advanced Search Architecture

### Multi-Tier Speed Strategy

```
Query → Cache Check → Quick Bucket Search → Vector Search → Text Fallback
  ↓         ↓              ↓                 ↓             ↓
0.01s    0.1-0.5s       1-3s              2-5s        Last Resort
```

### 1️⃣ **Cache Layer** (Instant)
- Response caching with TTL
- Instant answers for repeated queries
- Automatic cache management

### 2️⃣ **Quick Bucket Search** (0.1-0.5s)
- Pre-indexed department/label searches
- Pattern matching for common queries
- Optimized for bucket metadata

### 3️⃣ **Vector Search** (1-3s)
- FAISS-powered semantic search
- Optimized chunking strategy
- Reduced search parameters

### 4️⃣ **Text Fallback** (2-5s)
- Direct text matching
- Context-aware responses
- Comprehensive coverage

---

## 💬 Example Queries

| Category | Query | Expected Response Time |
|----------|-------|----------------------|
| 🔍 **Bucket Lookup** | `"show all buckets under dept: engineering"` | **0.1-0.5s** |
| 🏷️ **Label Search** | `"find buckets with label: backup"` | **0.1-0.5s** |
| 🔧 **Troubleshooting** | `"How to fix S3 error code 403?"` | **1-3s** |
| 📊 **Metadata** | `"Show requestor_email for Bucket-001"` | **0.1-0.5s** |
| 🛠️ **Admin Tasks** | `"How to purge versioned bucket in Cloudian?"` | **1-3s** |
| 🔄 **Cached Queries** | Any previously asked question | **0.01s** |

---

## 🔌 API Usage

### REST API Examples

```bash
# Health check (provider status, no secrets)
curl -X GET "http://localhost:8000/health"

# Query with citations
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "show all buckets under dept: engineering", "search_mode": "auto"}'

# Streaming (SSE)
curl -N -X POST "http://localhost:8000/ask/stream" \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I purge a versioned bucket?"}'
```

Example JSON response:

```json
{
  "answer": "Here are the buckets under dept: engineering...",
  "source": "quick_search",
  "response_time": 0.23,
  "citations": [],
  "follow_ups": []
}
```

### Postman Collection

```json
{
  "info": {
    "name": "S3 On-Prem AI Assistant v2.3.0 - Security & Deployability",
    "description": "Lightning-fast queries with performance metrics"
  },
  "item": [
    {
      "name": "Fast Department Search",
      "request": {
        "method": "POST",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\"question\": \"show all buckets under dept: engineering\"}"
        },
        "url": "http://localhost:8000/ask"
      }
    },
    {
      "name": "Performance Health Check",
      "request": {
        "method": "GET",
        "url": "http://localhost:8000/health"
      }
    }
  ]
}
```

## 🔧 Configuration

### Performance Settings (`config.py`)

```python
# Speed optimizations
VECTOR_SEARCH_K = 3      # Reduced from 5 for speed
CHUNK_SIZE = 800         # Optimized chunk size
CHUNK_OVERLAP = 100      # Optimized overlap
CACHE_TTL_HOURS = 24     # Response cache TTL
```

### Model Configuration

```python
# Fast model settings
MODEL = "phi3:mini"      # Much faster than mistral
TEMPERATURE = 0.3        # Balanced creativity/speed
NUM_PREDICT = 512        # Limit response length
```

---

## 📋 Troubleshooting

### Common Issues

1. **Slow first query**: Models loading (normal, cached afterward)
2. **No phi3:mini model**: Run `ollama pull phi3:mini`
3. **Empty responses**: Rebuild embeddings with `python build_embeddings_all.py`
4. **Memory issues**: Reduce `CHUNK_SIZE` in config.py

### Performance Optimization

```bash
# Clear cache for fresh start
rm -rf cache/

# Rebuild optimized embeddings
python build_embeddings_all.py

# Check model cache status
python -c "from model_cache import ModelCache; print(ModelCache.get_load_times())"
```

---


## 🧪 Tested Environment

- ✅ **Python 3.11**
- ✅ **Ubuntu 20.04+ / CentOS 7+ / Windows 10+**
- ✅ **LangChain 0.1+**
- ✅ **Streamlit 1.29+**
- ✅ **FastAPI 0.108+**
- ✅ **Ollama (PHI3-mini)**

---

## 📘 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

We welcome contributions! Areas of interest:

- 🏢 **Additional S3 vendor support**
- ⚡ **Performance optimizations**
- 🧠 **New AI models**
- 📊 **Enhanced monitoring**
- 🔍 **Better search algorithms**

### How to Contribute

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

## Security
- Set an API key by exporting `API_KEY` or in `docker-compose.yml`. Protected endpoints require header `X-API-Key: <value>`.
- LLM provider keys belong in `.env` (see `.env.example`) or the Streamlit Settings panel. `.env` is gitignored.
- Provider base URLs must use `https://`. Plain `http://` is accepted for local and private hosts (`localhost`, private IP addresses, Compose service names, `.local` and `.internal` names). To allow another trusted host name, list it in `LLM_HTTP_HOSTS` (comma-separated), for example `ollama.corp.example.com`.
- Configure allowed CORS origins via `CORS_ORIGINS` (comma-separated), for example `https://app.example.com`. The default is empty, which allows same-origin requests only.
- Note: FAISS loading uses a configurable flag `ALLOW_DANGEROUS_DESERIALIZATION` (default true). Keep indices in a trusted location.

## Docker Quickstart
```bash
# Build and run API + Ollama + Streamlit
docker compose -f deployment/docker-compose.yml up --build -d

# Pull model in Ollama container (first run)
docker exec -it $(docker ps -q -f name=ollama) ollama pull phi3:mini

# Call the API
curl -H "X-API-Key: $API_KEY" -X POST localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "show all buckets under dept: engineering"}'

# Chat UI
# http://localhost:8501
```

Ports are published on `127.0.0.1` only. The chat UI has no login, so put an authenticating reverse proxy in front of it, and set `API_KEY`, before giving other machines access.

---


<div align="center">

**⚡ Built for Speed • 🔒 Privacy-First • 🚀 Production-Ready**

*Made with ❤️ for the S3 storage community*

</div>
