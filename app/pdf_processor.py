import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import streamlit as st

from pdfminer import high_level
from pdfminer.layout import LAParams
from config.settings import Config


class PDFProcessor:
    """Handles PDF text extraction and processing"""
    
    def __init__(self):
        self.config = Config()
    
    def extract_text(self, pdf_file) -> Tuple[str, Dict]:
        """
        Extract text from a PDF file
        
        Args:
            pdf_file: Streamlit uploaded file object
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        try:
            # Save uploaded file to temporary location
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_file.getvalue())
                tmp_path = tmp_file.name
            
            # Extract text using PDFMiner
            text = high_level.extract_text(
                tmp_path,
                laparams=LAParams(
                    line_margin=0.5,
                    word_margin=0.1,
                    char_margin=2.0,
                    boxes_flow=0.5,
                    detect_vertical=True
                )
            )
            
            # Get metadata
            metadata = self._extract_metadata(tmp_path, pdf_file)
            
            # Clean up temporary file
            os.unlink(tmp_path)
            
            return text, metadata
            
        except Exception as e:
            st.error(f"Error extracting text from PDF: {str(e)}")
            return "", {}
    
    def _extract_metadata(self, pdf_path: str, pdf_file) -> Dict:
        """Extract metadata from PDF"""
        metadata = {
            'filename': pdf_file.name,
            'size_bytes': pdf_file.size,
            'size_mb': round(pdf_file.size / (1024 * 1024), 2),
            'pages': 0,
            'extraction_time': 0
        }
        
        try:
            # Get page count (simplified - could be enhanced)
            with open(pdf_path, 'rb') as f:
                content = f.read()
                # Count page markers (simplified approach)
                page_count = content.count(b'/Page')
                metadata['pages'] = page_count
        except:
            metadata['pages'] = 1  # Default if we can't determine
        
        return metadata
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess extracted text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Remove excessive spaces
            line = ' '.join(line.split())
            if line.strip():
                cleaned_lines.append(line)
        
        # Join lines with proper spacing
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Remove multiple consecutive newlines
        import re
        cleaned_text = re.sub(r'\n\s*\n', '\n\n', cleaned_text)
        
        return cleaned_text.strip()
    
    def chunk_text(self, text: str, chunk_size: int = None) -> List[str]:
        """
        Split text into manageable chunks
        
        Args:
            text: Input text
            chunk_size: Size of each chunk (default from config)
            
        Returns:
            List of text chunks
        """
        if chunk_size is None:
            chunk_size = self.config.CHUNK_SIZE
        
        if not text:
            return []
        
        # Simple chunking by character count
        chunks = []
        words = text.split()
        current_chunk = []
        current_size = 0
        
        for word in words:
            word_size = len(word) + 1  # +1 for space
            
            if current_size + word_size > chunk_size and current_chunk:
                # Save current chunk
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_size = word_size
            else:
                current_chunk.append(word)
                current_size += word_size
        
        # Add final chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def extract_key_sections(self, text: str) -> Dict[str, str]:
        """
        Extract key sections from text (headings, paragraphs, etc.)
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of section types and their content
        """
        sections = {
            'full_text': text,
            'paragraphs': [],
            'sentences': [],
            'key_phrases': []
        }
        
        # Split into paragraphs
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        sections['paragraphs'] = paragraphs
        
        # Split into sentences (simplified)
        import re
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        sections['sentences'] = sentences
        
        # Extract key phrases (simplified - could be enhanced with NLP)
        words = text.split()
        word_freq = {}
        for word in words:
            word = word.lower().strip('.,!?;:')
            if len(word) > 3:  # Only consider words longer than 3 chars
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get most frequent words as key phrases
        key_phrases = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        sections['key_phrases'] = [phrase for phrase, freq in key_phrases]
        
        return sections
    
    def process_pdf(self, pdf_file) -> Dict:
        """
        Complete PDF processing pipeline
        
        Args:
            pdf_file: Streamlit uploaded file object
            
        Returns:
            Dictionary containing processed text and metadata
        """
        # Extract text
        raw_text, metadata = self.extract_text(pdf_file)
        
        if not raw_text:
            return {}
        
        # Clean text
        cleaned_text = self.clean_text(raw_text)
        
        # Chunk text
        chunks = self.chunk_text(cleaned_text)
        
        # Extract sections
        sections = self.extract_key_sections(cleaned_text)
        
        # Prepare result
        result = {
            'raw_text': raw_text,
            'cleaned_text': cleaned_text,
            'chunks': chunks,
            'sections': sections,
            'metadata': metadata,
            'chunk_count': len(chunks),
            'word_count': len(cleaned_text.split()),
            'char_count': len(cleaned_text)
        }
        
        return result


# Convenience function for Streamlit
def process_pdf_file(pdf_file):
    """Convenience function to process a PDF file"""
    processor = PDFProcessor()
    return processor.process_pdf(pdf_file) 