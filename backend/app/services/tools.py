import os
import logging
from typing import List, Any
from dotenv import load_dotenv

# from crewai_tools import SerperDevTool
from crewai.tools import BaseTool
from pypdf import PdfReader
import pdfplumber

from app.core.config import settings

load_dotenv()

logger = logging.getLogger(__name__)

# Constants
MAX_PDF_PAGES: int = settings.max_pdf_pages
MIN_EXTRACTED_TEXT_LENGTH: int = settings.min_extracted_text_length

# Creating search tool
# search_tool = SerperDevTool()
search_tool = None  # Temporarily disabled

class FinancialDocumentTool(BaseTool):
    """Tool to read and extract data from financial PDF documents"""

    name: str = "Financial Document Reader"
    description: str = "Tool to read and extract data from financial PDF documents"

    def _run(self, path: str) -> str:
        """Extract text and tables from PDF file

        Args:
            path: Path to the PDF file

        Returns:
            Extracted text content or error message
        """
        if not os.path.exists(path):
            logger.error(f"PDF file not found: {path}")
            return "Error: File not found"

        try:
            return self._extract_with_pdfplumber(path)
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed for {path}, trying pypdf: {str(e)}")
            try:
                return self._extract_with_pypdf(path)
            except Exception as fallback_error:
                logger.error(f"Both PDF extraction methods failed for {path}: {str(fallback_error)}")
                return f"Error: Failed to process PDF with both methods. {str(fallback_error)}"

    def _extract_with_pdfplumber(self, path: str) -> str:
        """Extract content using pdfplumber for better table handling"""
        with pdfplumber.open(path) as pdf:
            if len(pdf.pages) > MAX_PDF_PAGES:
                error_msg = f"Error: PDF has {len(pdf.pages)} pages, which exceeds the maximum limit of {MAX_PDF_PAGES} pages."
                logger.warning(error_msg)
                return error_msg

            full_report = ""
            for page in pdf.pages:
                try:
                    text = page.extract_text()
                    tables = page.extract_tables()

                    if text:
                        full_report += text + "\n"

                    if tables:
                        full_report += self._format_tables(tables)

                    if not text and not tables:
                        full_report += "[Note: This page appears to be scanned or image-based. Text extraction may be limited.]\n"

                except Exception as e:
                    logger.warning(f"Error extracting from page: {str(e)}")
                    full_report += f"[Error extracting from page: {str(e)}]\n"

            if len(full_report.strip()) < MIN_EXTRACTED_TEXT_LENGTH:
                error_msg = "Error: Unable to extract sufficient text from the PDF. The document may be corrupted, scanned without OCR, or contain only images."
                logger.warning(error_msg)
                raise ValueError(error_msg)

            return full_report

    def _extract_with_pypdf(self, path: str) -> str:
        """Fallback extraction using pypdf"""
        reader = PdfReader(path)

        if reader.is_encrypted:
            error_msg = "Error: PDF is password-protected. Please provide an unprotected PDF."
            logger.warning(error_msg)
            raise ValueError(error_msg)

        if len(reader.pages) > MAX_PDF_PAGES:
            error_msg = f"Error: PDF has {len(reader.pages)} pages, which exceeds the maximum limit of {MAX_PDF_PAGES} pages."
            logger.warning(error_msg)
            raise ValueError(error_msg)

        full_report = ""
        for page in reader.pages:
            try:
                content = page.extract_text()
                if not content.strip():
                    full_report += "[Note: This page appears to be scanned or image-based. Text extraction may be limited.]\n"
                else:
                    content = content.replace('\n\n', '\n')
                    full_report += content + "\n"
            except Exception as e:
                logger.warning(f"Error extracting text from page: {str(e)}")
                full_report += f"[Error extracting text from page: {str(e)}]\n"

        if len(full_report.strip()) < MIN_EXTRACTED_TEXT_LENGTH:
            error_msg = "Error: Unable to extract sufficient text from the PDF. The document may be corrupted, scanned without OCR, or contain only images."
            logger.warning(error_msg)
            raise ValueError(error_msg)

        return full_report

    def _format_tables(self, tables: List[List[List[Any]]]) -> str:
        """Format extracted tables into readable text"""
        formatted = "\n[Tables Extracted]:\n"
        for i, table in enumerate(tables):
            formatted += f"Table {i+1}:\n"
            for row in table:
                formatted += " | ".join(str(cell) if cell else "" for cell in row) + "\n"
            formatted += "\n"
        return formatted

# Create an instance of the tool
financial_document_tool = FinancialDocumentTool()

class InvestmentTool:
    """Tool for investment analysis functionality"""

    @staticmethod
    def analyze_investment_tool(financial_document_data: str) -> str:
        """Process and analyze financial document data for investment insights

        Args:
            financial_document_data: Raw financial document text

        Returns:
            Investment analysis result
        """
        try:
            InvestmentTool._clean_text(financial_document_data)
            # TODO: Implement comprehensive investment analysis logic
            return "Investment analysis functionality to be implemented"
        except Exception as e:
            logger.error(f"Error in investment analysis: {str(e)}")
            return f"Error processing investment analysis: {str(e)}"

    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean up text formatting"""
        # Remove excessive whitespace
        cleaned = text
        i = 0
        while i < len(cleaned) - 1:
            if cleaned[i:i+2] == "  ":
                cleaned = cleaned[:i] + cleaned[i+1:]
            else:
                i += 1
        return cleaned

class RiskTool:
    """Tool for risk assessment functionality"""

    @staticmethod
    def create_risk_assessment_tool(financial_document_data: str) -> str:
        """Create risk assessment for financial document data

        Args:
            financial_document_data: Raw financial document text

        Returns:
            Risk assessment result
        """
        try:
            # TODO: Implement comprehensive risk assessment logic
            return "Risk assessment functionality to be implemented"
        except Exception as e:
            logger.error(f"Error in risk assessment: {str(e)}")
            return f"Error processing risk assessment: {str(e)}"