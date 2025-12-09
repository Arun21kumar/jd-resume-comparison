"""
Document Parser Module
Extracts text from various document formats (DOCX, PDF, TXT)
"""

from pathlib import Path
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentParser:
    """
    Parse documents and extract text content
    Supports: DOCX, TXT (PDF support can be added)
    """

    @staticmethod
    def parse_file(file_path: str) -> str:
        """
        Parse a document file and extract text

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text content

        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file doesn't exist
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Get file extension
        ext = path.suffix.lower()

        if ext == '.txt':
            return DocumentParser._parse_txt(file_path)
        elif ext == '.docx':
            return DocumentParser._parse_docx(file_path)
        elif ext == '.pdf':
            return DocumentParser._parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}. Supported formats: .txt, .docx, .pdf")

    @staticmethod
    def _parse_txt(file_path: str) -> str:
        """Parse plain text file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def _parse_docx(file_path: str) -> str:
        """
        Parse DOCX file and extract text

        Args:
            file_path: Path to DOCX file

        Returns:
            Extracted text
        """
        try:
            from docx import Document
        except ImportError:
            raise ImportError(
                "python-docx is required to parse DOCX files. "
                "Install it with: pip install python-docx"
            )

        logger.info(f"Parsing DOCX file: {file_path}")

        doc = Document(file_path)

        # Extract text from paragraphs
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text.strip())

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text.strip())

        full_text = '\n'.join(text_parts)
        logger.info(f"Extracted {len(full_text)} characters from DOCX")

        return full_text

    @staticmethod
    def _parse_pdf(file_path: str) -> str:
        """
        Parse PDF file and extract text

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text
        """
        try:
            import PyPDF2
        except ImportError:
            raise ImportError(
                "PyPDF2 is required to parse PDF files. "
                "Install it with: pip install PyPDF2"
            )

        logger.info(f"Parsing PDF file: {file_path}")

        text_parts = []

        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)

            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                if text.strip():
                    text_parts.append(text.strip())

        full_text = '\n'.join(text_parts)
        logger.info(f"Extracted {len(full_text)} characters from PDF")

        return full_text

    @staticmethod
    def auto_detect_type(file_path: str) -> str:
        """
        Auto-detect if file is JD or Resume based on filename

        Args:
            file_path: Path to file

        Returns:
            'jd' or 'resume'
        """
        filename = Path(file_path).name.lower()

        jd_keywords = ['jd', 'job description', 'job_description', 'position', 'vacancy', 'role']
        resume_keywords = ['resume', 'cv', 'curriculum', 'profile']

        # Check for JD keywords
        if any(keyword in filename for keyword in jd_keywords):
            return 'jd'

        # Check for resume keywords
        if any(keyword in filename for keyword in resume_keywords):
            return 'resume'

        # Default: assume it's a resume if it contains a name-like pattern
        # Otherwise assume JD
        if '-' in filename or any(char.isdigit() for char in filename):
            return 'resume'

        return 'jd'

