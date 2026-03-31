import logging
from typing import Annotated

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types

app = FastAPI(
    title="Secure OCR API",
    description="A simple, secure API for performing OCR using Gemini models.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["POST"], 
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf"
}

@app.post("/api/v1/ocr", summary="Perform OCR on an image")
async def perform_ocr(
    x_gemini_api_key: Annotated[str, Header(..., description="Your Gemini API Key")],
    file: Annotated[UploadFile, File(..., description="The image or PDF file to process")],
    language: Annotated[str, Form(description="Target language for the OCR output")] = "English",
):
    """
    Analyzes the uploaded file using the Gemini 2.5 Flash model and returns the extracted text.
    """
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type. Supported types: {', '.join(ALLOWED_CONTENT_TYPES)}"
        )

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {int(MAX_FILE_SIZE / (1024*1024))}MB."
        )
    if len(contents) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is empty."
        )

    try:
        client = genai.Client(api_key=x_gemini_api_key)
    except Exception as e:
        logger.error(f"Failed to initialize Gemini Client: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initialize OCR engine."
        )

    mime_type = file.content_type

    try:
        image_part = {"mime_type": mime_type, "data": contents}
        
        prompt = (
            f"Please perform Optical Character Recognition (OCR) on the attached document. "
            f"Extract all the text accurately. The primary language of the text is {language}. "
            "Return ONLY the extracted text exactly as it appears in the document. "
            "Do not add any markup like markdown code blocks or conversational text, "
            "unless the document itself contains it. Maintain the original formatting as much as possible."
        )

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                types.Part.from_bytes(data=contents, mime_type=mime_type),
                prompt
            ],
            config=types.GenerateContentConfig(
                temperature=0.0,
            )
        )
        
        return {"text": response.text}
        
    except genai.errors.APIError as e:
        logger.error(f"Gemini API Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED if "API key" in str(e).lower() else status.HTTP_502_BAD_GATEWAY,
            detail="Failed to process document with the AI provider. Please verify your API key and try again."
        )
    except Exception as e:
        logger.error(f"Unexpected error during OCR: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during processing."
        )
