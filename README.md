# OCR API

A lightweight FastAPI service for extracting text from images and PDFs using Google's Gemini models.

The API accepts a file upload plus a Gemini API key in the request header, sends the document to Gemini for OCR, and returns the extracted text as plain JSON.

## Features

- FastAPI-based HTTP API
- Supports `JPEG`, `PNG`, `WEBP`, and `PDF`
- Accepts a per-request Gemini API key via header
- Optional target language hint for better OCR output
- Built-in Swagger UI at `/docs`
- Example Python client included in [`client_example.py`](/home/amir-abbas/Desktop/backend_projects/ocr_api/client_example.py)

## Requirements

- Python `3.12+`
- A valid Gemini API key
- `uv` recommended for dependency management

## Installation

### Using `uv`

```bash
uv sync
```

### Using `pip`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Running The API

```bash
uv run uvicorn main:app --reload
```

The server starts on:

```text
http://127.0.0.1:8000
```

Interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## API Endpoint

### `POST /api/v1/ocr`

Extract text from an uploaded image or PDF.

#### Request

Headers:

- `X-Gemini-API-Key`: your Gemini API key

Multipart form fields:

- `file`: image or PDF file
- `language`: optional OCR language hint, default is `English`

#### Supported File Types

- `image/jpeg`
- `image/png`
- `image/webp`
- `application/pdf`

#### File Limits

- Maximum file size: `10 MB`
- Empty files are rejected

#### Success Response

```json
{
  "text": "Extracted document text..."
}
```

## Example Usage

### `curl`

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/ocr" \
  -H "X-Gemini-API-Key: YOUR_GEMINI_API_KEY" \
  -F "language=English" \
  -F "file=@/path/to/document.pdf;type=application/pdf"
```

### Python Example Client

The bundled example script depends on `requests`, which is not currently listed in the project dependencies.

Install it first if you want to use the script:

```bash
uv add requests
```

Run the bundled client:

```bash
uv run python client_example.py /path/to/file.pdf --key YOUR_GEMINI_API_KEY --lang English
```

Or use an environment variable:

```bash
export GEMINI_API_KEY=your_key_here
uv run python client_example.py /path/to/file.png
```

## Error Responses

Common HTTP responses:

- `400 Bad Request`: uploaded file is empty
- `401 Unauthorized`: invalid or rejected Gemini API key
- `413 Payload Too Large`: file exceeds `10 MB`
- `415 Unsupported Media Type`: file type is not allowed
- `500 Internal Server Error`: local server-side failure
- `502 Bad Gateway`: Gemini provider request failed

Error payload format:

```json
{
  "detail": "Error message"
}
```

## Notes

- The service uses the `gemini-2.5-flash` model for OCR.
- The API key is passed through on each request; the server does not read a Gemini key from environment variables.
- CORS is currently open to all origins, with `POST` allowed.
- The API returns only extracted text and does not add markdown or conversational wrapping around the OCR result.

## Project Files

- [`main.py`](/home/amir-abbas/Desktop/backend_projects/ocr_api/main.py): FastAPI application and OCR endpoint
- [`client_example.py`](/home/amir-abbas/Desktop/backend_projects/ocr_api/client_example.py): example client for local testing
- [`pyproject.toml`](/home/amir-abbas/Desktop/backend_projects/ocr_api/pyproject.toml): project metadata and dependencies
