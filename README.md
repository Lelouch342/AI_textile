# Indian Crafts Generator - RAG-Powered AI Design Tool

A research-grade application for generating authentic Indian craft designs using Retrieval-Augmented Generation (RAG) with 674 curated traditional patterns.

## 🎨 Features

- **RAG-Powered Generation**: Combines text descriptions and visual embeddings for culturally accurate designs
- **674 Authentic Patterns**: Curated collection from Gond, Madhubani, Warli, Paithani, and more
- **Persistent Chat Interface**: ChatGPT-style conversation history
- **ChromaDB Integration**: Efficient vector storage for both text and image embeddings
- **CLIP + Stable Diffusion**: State-of-the-art AI models for generation
- **Research-Grade Quality**: Built for academic presentations and conferences

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI**: REST API with chat management
- **ChromaDB**: Vector database for RAG (2 collections: text + images)
- **OpenCLIP**: Image-text embedding (ViT-B-32)
- **Stable Diffusion XL**: Image generation via Hugging Face
- **SQLAlchemy**: Chat persistence with SQLite

### Frontend (React + Vite)
- **React 18**: Modern component-based UI
- **React Router**: Navigation and routing
- **Axios**: API communication
- **CSS Modules**: Scoped styling
- **Lucide React**: Beautiful icons

## 📋 Prerequisites

- Python 3.10+
- Node.js 18+
- 8GB+ RAM (for CLIP + SD models)
- CUDA-compatible GPU (optional but recommended)

## 🚀 Installation

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file with your Hugging Face API key
echo "HF_API_KEY=your_hugging_face_api_key_here" > .env
```

### 2. Initialize RAG Database

```bash
# Setup text embeddings (ChromaDB)
python rag_setup.py

# Setup image embeddings (CLIP)
python rag_image_setup.py
```

**Note**: Place your craft images in `textile_data/` folder with structure:
```
textile_data/
├── gond/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── gond_description.txt
├── madhubani/
│   ├── image1.jpg
│   └── madhubani_description.txt
└── ...
```

### 3. Start Backend Server

```bash
# Development mode
uvicorn main_new:app --reload --port 8000

# Production mode
uvicorn main_new:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

## 📁 Project Structure

```
.
├── backend/
│   ├── models.py              # SQLAlchemy models (Chat, Message)
│   ├── schemas.py             # Pydantic schemas for validation
│   ├── database.py            # Database configuration
│   ├── controller_new.py      # API endpoints (chat + generation)
│   ├── services.py            # Business logic (RAG + generation)
│   ├── craft_registry.py      # Craft detection from filesystem
│   ├── main_new.py            # FastAPI app initialization
│   ├── rag_setup.py           # Text embeddings setup
│   ├── rag_image_setup.py     # Image embeddings setup
│   ├── requirements.txt       # Python dependencies
│   ├── textile_data/          # Your craft images and descriptions
│   ├── textile_db/            # ChromaDB persistent storage
│   └── chats.db               # SQLite database for chats
│
└── frontend/
    ├── src/
    │   ├── App.jsx            # Main app with routing
    │   ├── main.jsx           # React entry point
    │   ├── pages/
    │   │   ├── HomePage.jsx   # Landing page
    │   │   └── ChatPage.jsx   # Chat interface
    │   └── styles/
    │       ├── global.css     # Global styles
    │       ├── HomePage.module.css
    │       └── ChatPage.module.css
    ├── index.html
    ├── vite.config.js
    └── package.json
```

## 🎯 Usage

### Basic Workflow

1. **Access Homepage**: Navigate to `http://localhost:3000`
2. **Start Chat**: Click "Start Creating" to begin
3. **Generate Design**: Enter prompts like:
   - "Generate a Gond art with peacock motifs"
   - "Create Madhubani style with floral patterns"
   - "Warli tribal art depicting harvest festival"
4. **View History**: All chats are saved in sidebar
5. **Download**: Click download button on generated images

### API Endpoints

#### Chat Management
- `POST /api/chats` - Create new chat
- `GET /api/chats` - List all chats
- `GET /api/chats/{id}` - Get specific chat
- `PATCH /api/chats/{id}` - Update chat title
- `DELETE /api/chats/{id}` - Delete chat

#### Generation
- `POST /api/generate` - Generate image with optional chat_id
- `GET /api/retrieve` - Retrieve similar images by text query

## 🔬 Research Features

### RAG Pipeline

1. **Query Processing**: Extract craft styles from user prompt
2. **Text Retrieval**: Fetch authoritative descriptions from ChromaDB
3. **Image Retrieval**: Find visually similar patterns using CLIP
4. **Context Assembly**: Combine prompt + retrieved context
5. **Generation**: Use Stable Diffusion XL with cultural context
6. **Storage**: Save conversation history for analysis

### Evaluation Metrics

The system can be evaluated on:
- **Cultural Accuracy**: Adherence to traditional patterns
- **Visual Quality**: Image resolution and clarity
- **Retrieval Relevance**: RAG context quality
- **Generation Time**: End-to-end latency

## 🛠️ Configuration

### Environment Variables (.env)

```bash
# Required
HF_API_KEY=your_hugging_face_api_key

# Optional
CHROMA_PATH=textile_db
DATABASE_URL=sqlite:///./chats.db
```

### Model Configuration (services.py)

```python
# CLIP Model
MODEL_NAME = "ViT-B-32"
PRETRAINED = "laion2B-s34B-b79K"

# Stable Diffusion
HF_MODEL_NAME = "stabilityai/stable-diffusion-xl-base-1.0"

# Generation Parameters
guidance_scale = 8.5
num_inference_steps = 30
```

## 📊 Database Schema

### Chats Table
```sql
id: INTEGER PRIMARY KEY
title: VARCHAR(255)
created_at: DATETIME
updated_at: DATETIME
```

### Messages Table
```sql
id: INTEGER PRIMARY KEY
chat_id: INTEGER FOREIGN KEY
role: VARCHAR(50)  -- 'user' or 'assistant'
content: TEXT
image_data: TEXT  -- base64 encoded
created_at: DATETIME
```

## 🚨 Troubleshooting

### Backend Issues

**ChromaDB Error**: "Collection not found"
```bash
# Re-run setup scripts
python rag_setup.py
python rag_image_setup.py
```

**CUDA Out of Memory**
```python
# Use CPU instead (in services.py)
device = "cpu"
```

**Hugging Face API Timeout**
```python
# Increase timeout or use local models
client_hf = InferenceClient(api_key=HF_API_KEY, timeout=120)
```

### Frontend Issues

**CORS Errors**
- Ensure backend CORS is configured correctly
- Check that API_BASE in ChatPage.jsx matches your backend URL

**Chat Not Loading**
- Verify backend is running on port 8000
- Check browser console for API errors

## 📝 Research Paper Tips

### Key Points to Highlight

1. **RAG Architecture**: Dual-collection approach (text + images)
2. **Cultural Preservation**: 674 authentic patterns from 10+ traditions
3. **Multimodal Retrieval**: CLIP-based similarity search
4. **User Experience**: Chat-based interface for iterative refinement
5. **Evaluation**: Comparative study with baseline models

### Figures to Include

- System architecture diagram
- RAG pipeline flowchart
- Sample generated images with traditional references
- User interface screenshots
- Performance metrics (generation time, retrieval accuracy)

## 🙏 Credits

- **CLIP**: OpenAI's Contrastive Language-Image Pretraining
- **Stable Diffusion**: Stability AI
- **ChromaDB**: Vector database for AI applications
- **FastAPI**: Modern Python web framework
- **React**: Frontend library by Meta

## 📄 License

This is a research project. Please cite appropriately if used in academic work.

## 🤝 Contributing

This is an active research project. For questions or collaboration:
- Open an issue for bugs
- Submit PRs for improvements
- Contact for research collaboration

---

**Built for research excellence** 🎓
