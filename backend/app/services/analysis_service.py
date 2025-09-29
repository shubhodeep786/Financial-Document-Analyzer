import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import re
from typing import Dict, Any, Tuple

from crewai import Crew, Process

from app.services.agents import financial_analyst
from app.services.financial_metrics_calculator import calculate_financial_metrics
from app.tasks.task import analyze_financial_document, extract_financial_data
from app.core.exceptions import AnalysisError


class AnalysisService:
    """Service for handling document analysis operations"""

    def run_crew_sync(self, query: str, file_path: str) -> str:
        """Run the crew synchronously"""
        financial_crew = Crew(
            agents=[financial_analyst],
            tasks=[analyze_financial_document],
            process=Process.sequential,
        )

        result = financial_crew.kickoff({'query': query, 'file_path': file_path})
        return str(result)

    def run_data_extraction_sync(self, file_path: str) -> Dict[str, Any]:
        """Run data extraction crew synchronously"""
        extraction_crew = Crew(
            agents=[financial_analyst],
            tasks=[extract_financial_data],
            process=Process.sequential,
        )

        result = extraction_crew.kickoff({'file_path': file_path})
        return self._parse_extracted_data(str(result))

    async def run_crew(self, query: str, file_path: str, timeout: int = 300) -> str:
        """Run crew in thread pool to avoid blocking, with timeout"""
        loop = asyncio.get_event_loop()
        try:
            with ThreadPoolExecutor() as executor:
                result = await asyncio.wait_for(
                    loop.run_in_executor(executor, self.run_crew_sync, query, file_path),
                    timeout=timeout
                )
            return result
        except asyncio.TimeoutError:
            raise AnalysisError("Analysis timed out. Please try with a smaller document or simpler query.")

    async def run_data_extraction(self, file_path: str, timeout: int = 300) -> Dict[str, Any]:
        """Run data extraction in thread pool"""
        loop = asyncio.get_event_loop()
        try:
            with ThreadPoolExecutor() as executor:
                result = await asyncio.wait_for(
                    loop.run_in_executor(executor, self.run_data_extraction_sync, file_path),
                    timeout=timeout
                )
            return result
        except asyncio.TimeoutError:
            raise AnalysisError("Data extraction timed out.")

    def _parse_extracted_data(self, raw_result: str) -> Dict[str, Any]:
        """Parse the extracted data from LLM response"""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', raw_result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                # Convert string numbers to floats
                return self._convert_to_floats(data)
            else:
                # Fallback: return empty dict if no JSON found
                return {}
        except (json.JSONDecodeError, AttributeError):
            return {}

    def _convert_to_floats(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert string numbers to floats in the data dict"""
        converted = {}
        for key, value in data.items():
            if isinstance(value, str):
                # Try to convert to float
                try:
                    # Remove commas and other formatting
                    clean_value = value.replace(',', '').replace('$', '').replace('(', '').replace(')', '')
                    converted[key] = float(clean_value)
                except (ValueError, AttributeError):
                    converted[key] = None
            elif isinstance(value, (int, float)):
                converted[key] = float(value)
            else:
                converted[key] = value
        return converted

    async def analyze_financial_document(self, query: str, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Analyze financial document using crew AI and return both analysis and metrics"""
        # Check if OpenAI API key is available
        import os
        if not os.getenv("OPENAI_API_KEY"):
            # Return mock analysis for development
            mock_analysis = f"""Mock Analysis for development (OpenAI API key not configured):

Query: {query}
File: {file_path}

Financial Analysis Summary:
- This is a mock response since OpenAI API key is not set.
- In production, this would provide detailed financial analysis.
- Key metrics would be extracted from the document.
- Investment recommendations would be provided based on data.

Please set OPENAI_API_KEY environment variable for real analysis."""

            mock_data = {
                "total_revenue": 25000000000,
                "net_income": 2500000000,
                "total_assets": 50000000000,
                "current_assets": 20000000000,
                "current_liabilities": 15000000000,
                "shareholders_equity": 30000000000
            }

            return mock_analysis, calculate_financial_metrics(mock_data)

        # Run both analysis and data extraction
        analysis_result = await self.run_crew(query, file_path)
        extracted_data = await self.run_data_extraction(file_path)

        # Calculate financial metrics
        metrics = calculate_financial_metrics(extracted_data)

        return analysis_result, metrics