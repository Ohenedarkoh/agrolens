
import logging
import requests

from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel, Field
from fastapi.encoders import jsonable_encoder

import os
import secrets

from dotenv import load_dotenv

# Import the three components responsible for AI, validation and execution.
# Support both package imports and direct script imports.
try:
    from .deepseek_client import generate_sql
    from .sql_validator import validate_sql
    from .query_executor import execute_query
except ImportError:
    from deepseek_client import generate_sql
    from sql_validator import validate_sql
    from query_executor import execute_query


# Configure logging so application errors can be investigated.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create the FastAPI application.
app = FastAPI(
    title="AgroLens Text-to-SQL API",
    description="Ask questions about Ghana's agricultural market data.",
    version="1.0.0"
)


# Define the structure and validation rules for incoming questions.
class QueryRequest(BaseModel):
    # Require a question between 3 and 1,000 characters.
    question: str = Field(min_length=3, max_length=1000)


# Provide a simple endpoint to check whether the API is running.
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AgroLens Text-to-SQL API"
    }

def verify_api_key(api_key: str = Header(default=None, alias="X-API-Key")):
    """
    Verify that a request contains the correct AgroLens API key.
    """

    # Stop requests if the API key has not been configured.
    if not AGROLENS_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="API authentication is not configured."
        )

    # Reject requests that do not provide an API key.
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is required."
        )

    # Compare secrets safely rather than using ordinary string comparison.
    if not secrets.compare_digest(api_key, AGROLENS_API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid API key."
        )

    return True

# Accept a natural-language question and return warehouse results.
@app.post("/query", dependencies=[Depends(verify_api_key)])
def query_warehouse(request: QueryRequest):

    # Remove whitespace around the submitted question.
    question = request.question.strip()

    # Reject a question that contains only whitespace.
    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please provide a question."
        )

    try:
        # Step 1: Ask DeepSeek to translate the question into SQL.
        generated_sql = generate_sql(question)

        # Step 2: Validate the generated SQL before database execution.
        is_valid, message = validate_sql(generated_sql)

        # Stop the workflow if the SQL violates the validation rules.
        if not is_valid:
            logger.warning("Generated SQL rejected: %s", message)

            raise HTTPException(
                status_code=400,
                detail="Generated SQL failed validation."
            )

        # Step 3: Execute the validated SQL using the restricted AI reader.
        results = execute_query(generated_sql)

        # Step 4: Return the question, SQL and database results.
        # jsonable_encoder converts values such as Decimal into JSON-compatible values.
        return jsonable_encoder({
            "question": question,
            "sql": generated_sql,
            "columns": results["columns"],
            "rows": results["rows"],
            "row_count": results["row_count"]
        })

    # Preserve HTTP errors raised intentionally by the endpoint.
    except HTTPException:
        raise

    # Handle communication failures when contacting DeepSeek.
    except requests.RequestException:
        logger.exception("DeepSeek API request failed.")

        raise HTTPException(
            status_code=502,
            detail="Could not generate SQL from DeepSeek."
        )

    # Handle missing configuration or other expected value errors.
    except ValueError:
        logger.exception("SQL generation or validation failed.")

        raise HTTPException(
            status_code=400,
            detail="The question could not be processed safely."
        )

    # Handle errors raised by the Redshift query executor.
    except RuntimeError:
        logger.exception("Redshift query execution failed.")

        raise HTTPException(
            status_code=500,
            detail="The warehouse query could not be completed."
        )

# Read the API key without hardcoding the secret.
AGROLENS_API_KEY = os.getenv("AGROLENS_API_KEY")


