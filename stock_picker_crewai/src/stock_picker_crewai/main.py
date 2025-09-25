#!/usr/bin/env python
import sys
import warnings
import os
from datetime import datetime
from dotenv import load_dotenv

from stock_picker_crewai.crew import StockPicker

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run():
    """
    Run the research crew.
    """
    # Load environment variables from a .env file if present
    load_dotenv()

    # Validate SERPER_API_KEY for SerperDevTool
    serper_api_key = os.getenv('SERPER_API_KEY')
    if not serper_api_key:
        raise RuntimeError(
            "Missing SERPER_API_KEY. Set it in your environment or in a .env file."
        )
    inputs = {
        'sector': 'Technology',
        "current_date": str(datetime.now())
    }

    # Create and run the crew
    result = StockPicker().crew().kickoff(inputs=inputs)

    # Print the result
    print("\n\n=== FINAL DECISION ===\n\n")
    print(result.raw)


if __name__ == "__main__":
    run()
