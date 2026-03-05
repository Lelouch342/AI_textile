# Migration Guide: Old → New Architecture

## 🔄 What Changed

### Backend Changes

#### NEW FILES (Must Use)
- ✅ `main_new.py` → Replaces `main.py`
- ✅ `controller_new.py` → Replaces `controller.py`
- ✅ `models.py` → NEW: Database models for chats
- ✅ `schemas.py` → NEW: Pydantic validation schemas
- ✅ `database.py` → NEW: SQLAlchemy configuration
- ✅ `requirements.txt` → UPDATED with new dependencies

#### UNCHANGED FILES (Keep Using)
- ✅ `services.py` → Same file, no changes needed
- ✅ `craft_registry.py` → Same file
- ✅ `rag_setup.py` → Same file
- ✅ `rag_image_setup.py` → Same file
- ✅ `query_text.py` → Same file (optional, for testing)
- ✅ `query_image.py` → Same file (optional, for testing)

### Frontend Changes

#### COMPLETE REBUILD
- ❌ Old `App.jsx` → Single page, no routing
- ✅ New `App.jsx` → Router with HomePage + ChatPage
- ✅ `HomePage.jsx` → NEW: Landing page
- ✅ `ChatPage.jsx` → NEW: Chat interface with sidebar
- ✅ Enhanced CSS modules with professional styling

## 📊 Architecture Comparison

### Old Architecture
```
User → Single Page → API → Generate Image → Display
```

### New Architecture
```
User → Landing Page → Chat Interface → API → Database
                           ↓                    ↓
                      Sidebar with          Store chat
                      chat history          + messages
```

## 🗂️ File Structure Changes

### OLD Structure
```
project/
├── backend/
│   ├── main.py                 ❌ Replace
│   ├── controller.py           ❌ Replace
│   ├── services.py             ✅ Keep
│   └── ...
└── frontend/src/
    ├── App.jsx                 ❌ Replace
    ├── App.module.css          ❌ Replace
    └── main.jsx                ✅ Keep (minor update)
```

### NEW Structure
```
project/
├── backend/
│   ├── main_new.py             ✅ Use this
│   ├── controller_new.py       ✅ Use this
│   ├── models.py               ✅ NEW
│   ├── schemas.py              ✅ NEW
│   ├── database.py             ✅ NEW
│   ├── services.py             ✅ Same
│   ├── chats.db                ✅ Auto-created
│   └── ...
└── frontend/
    ├── src/
    │   ├── App.jsx             ✅ NEW (with routing)
    │   ├── main.jsx            ✅ Keep
    │   ├── pages/
    │   │   ├── HomePage.jsx    ✅ NEW
    │   │   └── ChatPage.jsx    ✅ NEW
    │   └── styles/
    │       ├── global.css      ✅ NEW
    │       ├── HomePage.module.css  ✅ NEW
    │       └── ChatPage.module.css  ✅ NEW
    ├── index.html              ✅ NEW
    ├── vite.config.js          ✅ NEW
    └── package.json            ✅ NEW
```

## 🔑 Key New Features

### 1. Persistent Chats
- **Old**: Each generation was isolated
- **New**: Conversations saved in SQLite database
- **Benefit**: Users can review history, continue conversations

### 2. Chat Management
- **Old**: No history tracking
- **New**: Create, list, view, delete chats
- **Benefit**: Professional user experience

### 3. Sidebar Navigation
- **Old**: Single-page interface
- **New**: ChatGPT-style sidebar with chat list
- **Benefit**: Easy navigation between conversations

### 4. Landing Page
- **Old**: Direct to generation form
- **New**: Professional homepage with feature showcase
- **Benefit**: Research conference presentation ready

### 5. Better UI/UX
- **Old**: Basic purple gradient design
- **New**: Professional ChatGPT-inspired interface
- **Benefit**: Publication-quality screenshots

## 🚀 Migration Steps

### Step 1: Backup Your Data
```bash
# Backup your textile_data folder
cp -r textile_data textile_data_backup

# Backup your ChromaDB
cp -r textile_db textile_db_backup
```

### Step 2: Install New Dependencies

**Backend**:
```bash
cd backend
pip install sqlalchemy  # NEW dependency
```

**Frontend**:
```bash
cd frontend
npm install react-router-dom axios  # NEW dependencies
```

### Step 3: Update File References

Replace these imports:

**Backend** (if you have custom code):
```python
# OLD
from controller import router
from main import app

# NEW
from controller_new import router
from main_new import app
```

**Frontend**: No manual imports needed, everything is organized in new structure

### Step 4: Initialize Database
```bash
cd backend
# Database will auto-initialize when you start the server
uvicorn main_new:app --reload
```

### Step 5: Test Everything
1. Backend: http://localhost:8000/docs
2. Frontend: http://localhost:3000
3. Create a chat
4. Generate an image
5. Check sidebar shows chat history

## 📝 API Changes

### NEW Endpoints

```
POST   /api/chats              # Create chat
GET    /api/chats              # List chats
GET    /api/chats/{id}         # Get chat
PATCH  /api/chats/{id}         # Update chat
DELETE /api/chats/{id}         # Delete chat
GET    /api/chats/{id}/messages # Get messages
```

### MODIFIED Endpoints

```
POST /api/generate
  OLD: { "prompt": "..." }
  NEW: { "prompt": "...", "chat_id": 123 }  # chat_id is optional
```

### UNCHANGED Endpoints

```
GET /api/retrieve?query=...    # Still works the same
```

## ⚠️ Breaking Changes

### 1. API Path Prefix
- **Old**: `/generate`, `/retrieve`
- **New**: `/api/generate`, `/api/retrieve`
- **Fix**: Update any external API calls

### 2. Generate Response
- **Old**: Returns just image data
- **New**: Also saves to database if chat_id provided
- **Impact**: Minimal - still returns same format

### 3. Frontend Port
- **Old**: No specific port (Vite default 5173)
- **New**: Configured to port 3000
- **Fix**: Update any bookmarks or references

## ✅ Testing Checklist

After migration, verify:

- [ ] Backend starts without errors
- [ ] Frontend starts on port 3000
- [ ] Landing page loads correctly
- [ ] Can navigate to /chat
- [ ] Can create new chat
- [ ] Can generate image
- [ ] Image appears in chat
- [ ] Chat appears in sidebar
- [ ] Can switch between chats
- [ ] Can delete chat
- [ ] Can download image
- [ ] API docs work at /docs

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'models'"
```bash
# You're in the wrong directory or file structure is wrong
cd backend
python -c "import models"  # Should work
```

### "sqlite3.OperationalError: no such table: chats"
```bash
# Database not initialized
# Just restart the server, it auto-initializes
uvicorn main_new:app --reload
```

### "CORS policy error"
```bash
# Backend not running or wrong URL
# Check that backend is on port 8000
curl http://localhost:8000/health
```

### "Cannot GET /chat/1"
```bash
# Frontend routing issue
# Make sure you're using the new App.jsx with Router
```

## 💡 Keeping Both Versions

If you want to keep both old and new:

```bash
backend/
├── main.py           # Old version
├── main_new.py       # New version
├── controller.py     # Old
├── controller_new.py # New
└── ...

# Run old version:
uvicorn main:app --port 8001

# Run new version:
uvicorn main_new:app --port 8000
```

## 🎓 For Research Paper

Update your methodology section to mention:

1. **Enhanced Architecture**: Chat-based interface with persistence
2. **User Study**: Can now track user interactions across sessions
3. **Evaluation**: Chat history enables qualitative analysis
4. **Deployment**: Production-ready with proper database management

## 🆘 Need Help?

If migration fails:
1. Check all files are in correct locations
2. Verify all dependencies installed
3. Ensure .env file has HF_API_KEY
4. Try fresh install in new directory
5. Compare with provided file structure

## ✨ What You Gain

- ✅ Professional user interface
- ✅ Persistent conversation history
- ✅ Better user experience
- ✅ Research conference ready
- ✅ Scalable architecture
- ✅ Publication-quality screenshots

---

**Your old code still works!** The new version is additive, not replacing your core RAG logic.
