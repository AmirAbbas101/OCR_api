import argparse
import os
import requests

API_URL = "http://127.0.0.1:8000/api/v1/ocr"

def extract_text(file_path, api_key, language="English"):
    """
    Sends an image or PDF to the OCR API and returns the extracted text.
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return

    # Determine a realistic content type purely based on file extension for the example
    ext = file_path.lower().split('.')[-1]
    content_types = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'webp': 'image/webp',
        'pdf': 'application/pdf'
    }
    content_type = content_types.get(ext, 'application/octet-stream')
    
    headers = {
        "X-Gemini-API-Key": api_key,
    }
    
    data = {"language": language}
    
    with open(file_path, "rb") as f:
        # requests requires a tuple (filename, fileobj, content_type) for files
        files = {
            "file": (os.path.basename(file_path), f, content_type)
        }
        
        print(f"Sending request to {API_URL}...")
        try:
            response = requests.post(API_URL, headers=headers, data=data, files=files)
            
            if response.status_code == 200:
                result = response.json()
                print("\n--- OCR Extracted Text ---")
                print(result.get("text", ""))
                print("--------------------------\n")
            else:
                print(f"Error: API returned status code {response.status_code}")
                try:
                    print("Details:", response.json().get("detail"))
                except:
                    print(response.text)
                    
        except requests.exceptions.RequestException as e:
            print(f"Connection Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test Script for OCR API")
    parser.add_argument("file", help="Path to the image or PDF file to analyze")
    parser.add_argument("--key", help="Gemini API Key. Can also use GEMINI_API_KEY env var.", 
                        default=os.environ.get("GEMINI_API_KEY"))
    parser.add_argument("--lang", help="Target language", default="English")
    
    args = parser.parse_args()
    
    if not args.key:
        print("Please provide a Gemini API Key via --key or GEMINI_API_KEY environment variable.")
        exit(1)
        
    extract_text(args.file, args.key, args.lang)
