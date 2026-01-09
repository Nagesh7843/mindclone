#!/usr/bin/env python
import sys
import json
import os

try:
    import PyPDF2
except ImportError:
    print("PyPDF2 not installed. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "PyPDF2"])
    import PyPDF2

pdf_file = r"C:\Users\n2005\OneDrive\Documents\THE-INTELLIGENT-INVESTOR.pdf"

try:
    print(f"Extracting text from {pdf_file}...")
    with open(pdf_file, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        print(f"Total pages: {len(reader.pages)}")
        
        # Extract all text
        text = ""
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Page {i+1} ---\n{page_text}"
            if (i + 1) % 10 == 0:
                print(f"  Extracted {i+1} pages...")
    
    print(f"Extracted {len(text)} characters")
    
    # Split into chunks (max 5000 chars per item to avoid 422 error)
    chunk_size = 5000
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        if chunk.strip():
            chunks.append(chunk)
    
    print(f"Split into {len(chunks)} chunks")
    
    # Ingest in batches (max 10 chunks per API call)
    import urllib.request
    for batch_idx in range(0, len(chunks), 10):
        batch_chunks = chunks[batch_idx:batch_idx+10]
        batch = {
            "items": [
                {
                    "text": chunk,
                    "source": "pdf-stock-market-encyclopedia"
                } 
                for chunk in batch_chunks
            ]
        }
        
        print(f"Ingesting batch {batch_idx//10 + 1} ({len(batch_chunks)} chunks)...")
        req = urllib.request.Request(
            'http://127.0.0.1:8001/ingest/batch',
            data=json.dumps(batch).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                result = json.loads(resp.read().decode())
                print(f"  Status: {resp.status}, Result: {result}")
        except Exception as e:
            print(f"  ERROR: {e}")
    
    print("✓ PDF ingested successfully!")
    
except FileNotFoundError:
    print(f"ERROR: File '{pdf_file}' not found in {os.getcwd()}")
    print("Available files:")
    import os
    for f in os.listdir('.'):
        if f.endswith('.pdf'):
            print(f"  - {f}")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
