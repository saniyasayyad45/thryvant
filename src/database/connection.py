
"""
THRYVANT - PostgreSQL Connection
Supports local environment variables and Streamlit Cloud secrets.
"""

import os

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Load local environment variables during development
load_dotenv()

# Read the database URL from environment variables first
DATABASE_URL = os.getenv("DATABASE_URL")

# If unavailable, try Streamlit Cloud secrets
if not DATABASE_URL:
    try:
        DATABASE_URL = st.secrets.get("DATABASE_URL")
    except Exception:
        DATABASE_URL = None

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is missing. Configure it in your .env "
        "file or Streamlit Cloud secrets."
    )

# Create a reusable database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


def test_connection():
    """Test the PostgreSQL database connection."""

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))

            print("Database connection successful!")
            print("Test query result:", result.scalar())

    except SQLAlchemyError as error:
        print("Database connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    test_connection()
