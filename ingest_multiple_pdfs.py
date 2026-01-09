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

# List of PDFs to ingest
pdf_files = [
    r"C:\Users\n2005\OneDrive\Documents\Warren-Buffett-and-the-Interpretation-of-Financial-Statements.pdf",
    r"C:\Users\n2005\OneDrive\Documents\The-Warren-Buffett-Way.pdf"
]

import urllib.request

def ingest_pdf(pdf_file):
    """Extract and ingest a single PDF"""
    try:
        print(f"\n{'='*60}")
        print(f"Extracting text from {os.path.basename(pdf_file)}...")
        print(f"{'='*60}")
        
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
        
        # Split into chunks (max 5000 chars per item)
        chunk_size = 5000
        chunks = []
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i+chunk_size]
            if chunk.strip():
                chunks.append(chunk)
        
        print(f"Split into {len(chunks)} chunks")
        
        # Ingest in batches (max 10 chunks per API call)
        for batch_idx in range(0, len(chunks), 10):
            batch_chunks = chunks[batch_idx:batch_idx+10]
            batch = {
                "items": [
                    {
                        "text": chunk,
                        "source": f"pdf-{os.path.splitext(os.path.basename(pdf_file))[0]}"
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
                    print(f"  Status: {resp.status}, {result.get('total_chunks', 0)} chunks added")
            except Exception as e:
                print(f"  ERROR: {e}")
                return False
        
        print(f"✓ {os.path.basename(pdf_file)} ingested successfully!")
        return True
        
    except FileNotFoundError:
        print(f"ERROR: File '{pdf_file}' not found")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

# Ingest all PDFs
print("\n" + "="*60)
print("BATCH PDF INGEST")
print("="*60)

success_count = 0
for pdf in pdf_files:
    if ingest_pdf(pdf):
        success_count += 1

print(f"\n{'='*60}")
print(f"SUMMARY: {success_count}/{len(pdf_files)} PDFs ingested successfully")
print(f"{'='*60}")
