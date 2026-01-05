from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import base64
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

app = FastAPI()
client = Groq(api_key=GROQ_API_KEY)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RequestModel(BaseModel):
    prompt: str
    image: str  # base64 encoded image

conversation_buffer: List[Dict] = []

@app.post("/generate")
def generate_response(request: RequestModel):
    try:
        # Validate base64
        try:
            base64.b64decode(request.image)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid base64 image string")

        # Add user message
        conversation_buffer.append({
            "role": "user",
            "content": [
                {"type": "text", "text": request.prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{request.image}"}}
            ]
        })

        # Query Groq API (vision-capable model)
        chat_completion = client.chat.completions.create(
            messages=conversation_buffer,
            model="meta-llama/llama-4-scout-17b-16e-instruct"
        )

        response_text = chat_completion.choices[0].message.content

        # Append assistant's response to buffer
        conversation_buffer.append({
            "role": "assistant",
            "content": response_text
        })

        return {"response": response_text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
