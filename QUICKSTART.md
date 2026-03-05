# 🚀 Quick Start Guide

Get your Indian Crafts Generator running in 5 minutes!

## ⚡ Super Quick Setup (For Demo)

### Step 1: Backend (2 minutes)

```bash
cd backend

# Install dependencies
pip install fastapi uvicorn sqlalchemy chromadb open-clip-torch \
    huggingface-hub pillow python-dotenv sentence-transformers

# Add your HF API key
echo "HF_API_KEY=hf_..." > .env

# Initialize databases (if you have textile_data ready)
python rag_setup.py
python rag_image_setup.py

# Start server
uvicorn main_new:app --reload
```

### Step 2: Frontend (2 minutes)

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### Step 3: Open Browser

Navigate to: `http://localhost:3000`

## 🎯 First Generation

Try these prompts:

1. **"Generate a Gond art with peacock motifs"**
2. **"Create Madhubani style with floral patterns"**
3. **"Warli tribal art depicting harvest scene"**

## 📦 What You Need

### Required Files

```
backend/
├── textile_data/          # YOUR IMAGES GO HERE
│   ├── gond/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   │   └── gond_description.txt
│   ├── madhubani/
│   └── ...
└── .env                   # YOUR HF API KEY

frontend/
└── (all files provided)
```

### Get Hugging Face API Key

1. Go to: https://huggingface.co/settings/tokens
2. Create new token (read access)
3. Copy token
4. Add to `backend/.env`:
   ```
   HF_API_KEY=hf_your_token_here
   ```

## 🔧 If Something Breaks

### Backend won't start?
```bash
# Check if port 8000 is free
lsof -i :8000

# Install missing dependency
pip install <package-name>
```

### Frontend won't start?
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install
```

### ChromaDB errors?
```bash
# Re-initialize databases
cd backend
python rag_setup.py
python rag_image_setup.py
```

## 🎓 For Conference Demo

### Professional Setup

1. **Clean URLs**: Use nginx reverse proxy
2. **HTTPS**: Add SSL certificate
3. **Production Build**:
   ```bash
   cd frontend
   npm run build
   # Serve dist/ folder
   ```
4. **Multiple Workers**:
   ```bash
   uvicorn main_new:app --workers 4 --host 0.0.0.0
   ```

### Demo Script

1. Show landing page → Explain architecture
2. Click "Start Creating" → Show interface
3. Enter prompt → Explain RAG process
4. Show chat history → Demonstrate persistence
5. Download image → Show output quality

## 💡 Pro Tips

- **Faster Generation**: Use GPU instead of CPU
- **Better Quality**: Increase `num_inference_steps` in services.py
- **More Variety**: Add more craft images to textile_data/
- **Custom Styles**: Edit description.txt files for each craft

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| "No module named 'chromadb'" | `pip install chromadb` |
| "CORS error" | Check backend is running on 8000 |
| "Collection not found" | Run `rag_setup.py` and `rag_image_setup.py` |
| "HF API timeout" | Check your HF_API_KEY or internet |
| Chat not saving | Database initialized? Check `chats.db` exists |

## 🎉 You're Ready!

Your application should now be running at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

Happy generating! 🎨
