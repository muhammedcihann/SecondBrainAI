from fastapi import FastAPI, APIRouter, UploadFile, File, Form, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import base64
import io
import PyPDF2
from docx import Document
from PIL import Image
from google import genai
from google.genai import types
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Configure Gemini
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'buraya key gelecek')
gemini_client = None
if GEMINI_API_KEY and GEMINI_API_KEY != 'buraya key gelecek':
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============ MODELS ============
class Folder(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True

class FolderCreate(BaseModel):
    name: str

class FileMetadata(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    folder_id: str
    name: str
    file_type: str
    content: str  # Extracted text content
    embedding: Optional[List[float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True

class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    folder_id: Optional[str] = None
    query: str
    response: str
    context_used: List[str] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True

class ChatRequest(BaseModel):
    query: str
    folder_id: Optional[str] = None

class SearchRequest(BaseModel):
    query: str
    folder_id: Optional[str] = None
    top_k: int = 5

# ============ HELPER FUNCTIONS ============

def extract_text_from_txt(file_content: bytes) -> str:
    """Extract text from TXT file"""
    try:
        return file_content.decode('utf-8')
    except:
        return file_content.decode('latin-1')

def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return ""

def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file"""
    try:
        docx_file = io.BytesIO(file_content)
        doc = Document(docx_file)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        return ""

async def extract_text_from_image(file_content: bytes) -> str:
    """Extract text from image using Gemini Vision"""
    try:
        if GEMINI_API_KEY == 'buraya key gelecek' or gemini_client is None:
            return "[IMAGE: OCR not available - Please configure GEMINI_API_KEY]"
        
        # Convert to base64 for Gemini
        import base64
        image_b64 = base64.b64encode(file_content).decode('utf-8')
        
        # Use new Gemini API
        prompt = "Extract all text from this image. If there's no text, describe what you see in detail."
        response = gemini_client.models.generate_content(
            model='gemini-1.5-pro',
            contents=[prompt, types.Part.from_bytes(data=file_content, mime_type='image/jpeg')]
        )
        return response.text
    except Exception as e:
        logger.error(f"Image OCR error: {e}")
        return "[IMAGE: OCR failed]"

async def process_file_content(file_content: bytes, file_type: str) -> str:
    """Process file and extract text based on file type"""
    file_type_lower = file_type.lower()
    
    if file_type_lower == 'txt':
        return extract_text_from_txt(file_content)
    elif file_type_lower == 'pdf':
        return extract_text_from_pdf(file_content)
    elif file_type_lower in ['doc', 'docx']:
        return extract_text_from_docx(file_content)
    elif file_type_lower in ['jpg', 'jpeg', 'png']:
        return await extract_text_from_image(file_content)
    else:
        return f"[Unsupported file type: {file_type}]"

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    
    return chunks

async def generate_embedding(text: str) -> List[float]:
    """Generate embedding using Gemini"""
    try:
        if GEMINI_API_KEY == 'buraya key gelecek' or gemini_client is None:
            # Return dummy embedding for testing
            return [0.1] * 768
        
        # Use new Gemini embeddings API
        response = gemini_client.models.embed_content(
            model='text-embedding-004',
            contents=text
        )
        return response.embeddings[0].values
    except Exception as e:
        logger.error(f"Embedding generation error: {e}")
        return [0.0] * 768

# ============ API ENDPOINTS ============

@api_router.get("/")
async def root():
    return {"message": "Multimodal RAG API", "status": "running"}

# Folder endpoints
@api_router.post("/folders", response_model=Folder)
async def create_folder(folder: FolderCreate):
    folder_obj = Folder(name=folder.name)
    folder_dict = folder_obj.model_dump(by_alias=True)
    await db.folders.insert_one(folder_dict)
    return folder_obj

@api_router.get("/folders", response_model=List[Folder])
async def get_folders():
    folders = await db.folders.find().to_list(1000)
    return [Folder(**folder) for folder in folders]

@api_router.delete("/folders/{folder_id}")
async def delete_folder(folder_id: str):
    # Delete folder and all its files
    await db.folders.delete_one({"_id": folder_id})
    await db.files.delete_many({"folder_id": folder_id})
    return {"message": "Folder deleted successfully"}

# File endpoints
@api_router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    folder_id: str = Form(...)
):
    try:
        # Read file content
        file_content = await file.read()
        
        # Extract file type
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'unknown'
        
        # Process file and extract text
        extracted_text = await process_file_content(file_content, file_extension)
        
        # Generate embedding for the entire content
        embedding = await generate_embedding(extracted_text[:5000])  # Limit to first 5000 chars for embedding
        
        # Create file metadata
        file_obj = FileMetadata(
            folder_id=folder_id,
            name=file.filename,
            file_type=file_extension,
            content=extracted_text,
            embedding=embedding
        )
        
        file_dict = file_obj.model_dump(by_alias=True)
        await db.files.insert_one(file_dict)
        
        return {
            "message": "File uploaded successfully",
            "file_id": file_obj.id,
            "extracted_length": len(extracted_text)
        }
    except Exception as e:
        logger.error(f"File upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/files")
async def get_files(folder_id: Optional[str] = None):
    query = {"folder_id": folder_id} if folder_id else {}
    files = await db.files.find(query).to_list(1000)
    # Don't return full content and embeddings in list view
    return [{
        "_id": f["_id"],
        "folder_id": f["folder_id"],
        "name": f["name"],
        "file_type": f["file_type"],
        "created_at": f["created_at"],
        "content_preview": f["content"][:200] + "..." if len(f.get("content", "")) > 200 else f.get("content", "")
    } for f in files]

@api_router.delete("/files/{file_id}")
async def delete_file(file_id: str):
    await db.files.delete_one({"_id": file_id})
    return {"message": "File deleted successfully"}

# Search endpoint
@api_router.post("/search")
async def search(request: SearchRequest):
    try:
        # Generate query embedding
        query_embedding = await generate_embedding(request.query)
        
        # Build MongoDB query
        mongo_query = {}
        if request.folder_id:
            mongo_query["folder_id"] = request.folder_id
        
        # Get all files (with embeddings)
        files = await db.files.find(mongo_query).to_list(1000)
        
        if not files:
            return {"results": [], "message": "No files found"}
        
        # Calculate similarity scores
        results = []
        for file in files:
            if file.get('embedding'):
                file_embedding = np.array(file['embedding']).reshape(1, -1)
                query_emb = np.array(query_embedding).reshape(1, -1)
                similarity = cosine_similarity(query_emb, file_embedding)[0][0]
                
                results.append({
                    "file_id": file["_id"],
                    "file_name": file["name"],
                    "content": file["content"][:500] + "..." if len(file["content"]) > 500 else file["content"],
                    "similarity_score": float(similarity)
                })
        
        # Sort by similarity and return top k
        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return {"results": results[:request.top_k]}
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Chat endpoint (RAG)
@api_router.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Search for relevant context
        search_request = SearchRequest(
            query=request.query,
            folder_id=request.folder_id,
            top_k=3
        )
        search_results = await search(search_request)
        
        # Build context from search results
        context_parts = []
        context_ids = []
        for result in search_results.get("results", []):
            context_parts.append(f"[{result['file_name']}]: {result['content']}")
            context_ids.append(result['file_id'])
        
        context = "\n\n".join(context_parts)
        
        # Generate response using Gemini
        if GEMINI_API_KEY == 'buraya key gelecek' or gemini_client is None:
            response_text = "⚠️ GEMINI API KEY henüz ayarlanmadı. Lütfen backend/.env dosyasında GEMINI_API_KEY'i güncelleyin.\n\nBulduğum ilgili dökümanlar:\n" + context
        else:
            prompt = f"""Sen bir teknik dokümantasyon asistanısın. Sana verilen context'e dayanarak kullanıcının sorusunu yanıtla.

Context (İlgili Dökümanlar):
{context}

Kullanıcı Sorusu: {request.query}

Lütfen:
1. Sadece verilen context'teki bilgileri kullan
2. Eğer cevabı context'te bulamıyorsan, bunu açıkça belirt
3. Teknik ve detaylı bir yanıt ver
4. Hangi dosyadan bilgi aldığını belirt"""

            response = gemini_client.models.generate_content(
                model='gemini-1.5-pro',
                contents=prompt
            )
            response_text = response.text
        
        # Save chat history
        chat_obj = ChatMessage(
            folder_id=request.folder_id,
            query=request.query,
            response=response_text,
            context_used=context_ids
        )
        
        chat_dict = chat_obj.model_dump(by_alias=True)
        await db.chat_history.insert_one(chat_dict)
        
        return {
            "response": response_text,
            "context_used": len(context_ids),
            "sources": [r['file_name'] for r in search_results.get("results", [])]
        }
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/chat/history")
async def get_chat_history(folder_id: Optional[str] = None, limit: int = 50):
    query = {"folder_id": folder_id} if folder_id else {}
    history = await db.chat_history.find(query).sort("timestamp", -1).limit(limit).to_list(limit)
    return [ChatMessage(**msg) for msg in history]

# Include the router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
