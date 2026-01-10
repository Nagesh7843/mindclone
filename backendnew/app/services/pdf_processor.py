# backendnew/app/services/pdf_processor.py

import logging
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Enhanced PDF processing with metadata extraction"""
    
    def __init__(self):
        self.supported_formats = [".pdf"]
        try:
            import PyPDF2
            self.pypdf2 = PyPDF2
            self.pdf_available = True
            logger.info("PDF processing available with PyPDF2")
        except ImportError:
            self.pdf_available = False
            logger.warning("PyPDF2 not available - PDF processing disabled")
    
    def extract_pdf_with_metadata(
        self,
        file_path: str,
        chunk_size: int = 5000,
        overlap: int = 200
    ) -> Dict:
        """
        Extract text and metadata from PDF file
        
        Returns:
            {
                'text': str,
                'chunks': List[Dict],
                'metadata': Dict,
                'page_count': int,
                'file_hash': str
            }
        """
        if not self.pdf_available:
            raise ImportError("PyPDF2 not installed. Install with: pip install PyPDF2")
        
        try:
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                raise FileNotFoundError(f"PDF file not found: {file_path}")
            
            # Calculate file hash for deduplication
            file_hash = self._calculate_file_hash(file_path)
            
            logger.info(f"Processing PDF: {file_path_obj.name}")
            
            with open(file_path, 'rb') as f:
                reader = self.pypdf2.PdfReader(f)
                page_count = len(reader.pages)
                
                # Extract PDF metadata
                pdf_metadata = reader.metadata if reader.metadata else {}
                metadata = {
                    'filename': file_path_obj.name,
                    'file_size': file_path_obj.stat().st_size,
                    'file_hash': file_hash,
                    'page_count': page_count,
                    'created_at': datetime.now().isoformat(),
                    'pdf_title': pdf_metadata.get('/Title', ''),
                    'pdf_author': pdf_metadata.get('/Author', ''),
                    'pdf_subject': pdf_metadata.get('/Subject', ''),
                    'pdf_creator': pdf_metadata.get('/Creator', ''),
                }
                
                # Extract text from all pages
                full_text = ""
                page_texts = []
                
                for page_num, page in enumerate(reader.pages, start=1):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():
                            page_texts.append({
                                'page_number': page_num,
                                'text': page_text,
                                'char_count': len(page_text)
                            })
                            full_text += f"\n\n--- Page {page_num} ---\n\n{page_text}"
                        
                        if page_num % 10 == 0:
                            logger.debug(f"Processed {page_num}/{page_count} pages")
                    
                    except Exception as e:
                        logger.warning(f"Error extracting page {page_num}: {e}")
                        continue
                
                logger.info(f"Extracted {len(full_text)} characters from {len(page_texts)} pages")
                
                # Create chunks with page tracking
                chunks = self._create_chunks_with_pages(
                    page_texts=page_texts,
                    chunk_size=chunk_size,
                    overlap=overlap,
                    base_metadata=metadata
                )
                
                return {
                    'text': full_text,
                    'chunks': chunks,
                    'metadata': metadata,
                    'page_count': page_count,
                    'file_hash': file_hash,
                    'extracted_pages': len(page_texts)
                }
        
        except Exception as e:
            logger.error(f"PDF processing error: {e}")
            raise
    
    def _create_chunks_with_pages(
        self,
        page_texts: List[Dict],
        chunk_size: int,
        overlap: int,
        base_metadata: Dict
    ) -> List[Dict]:
        """Create chunks while preserving page information"""
        chunks = []
        chunk_id = 1
        
        for page_info in page_texts:
            page_num = page_info['page_number']
            page_text = page_info['text']
            
            # Split page into chunks if needed
            if len(page_text) <= chunk_size:
                # Entire page fits in one chunk
                chunks.append({
                    'chunk_id': chunk_id,
                    'text': page_text,
                    'page_number': page_num,
                    'page_range': f"{page_num}",
                    'char_count': len(page_text),
                    'metadata': {
                        **base_metadata,
                        'chunk_type': 'full_page'
                    }
                })
                chunk_id += 1
            else:
                # Page needs multiple chunks
                for i in range(0, len(page_text), chunk_size - overlap):
                    chunk_text = page_text[i:i + chunk_size]
                    if chunk_text.strip():
                        chunks.append({
                            'chunk_id': chunk_id,
                            'text': chunk_text,
                            'page_number': page_num,
                            'page_range': f"{page_num}",
                            'char_count': len(chunk_text),
                            'metadata': {
                                **base_metadata,
                                'chunk_type': 'page_partial',
                                'page_offset': i
                            }
                        })
                        chunk_id += 1
        
        logger.info(f"Created {len(chunks)} chunks from {len(page_texts)} pages")
        return chunks
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of file for deduplication"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def is_pdf(self, file_path: str) -> bool:
        """Check if file is a PDF"""
        return Path(file_path).suffix.lower() == '.pdf'
    
    def extract_simple(self, file_path: str) -> str:
        """Simple text extraction without chunking (backward compatible)"""
        result = self.extract_pdf_with_metadata(file_path)
        return result['text']


# Global instance
pdf_processor = PDFProcessor()
