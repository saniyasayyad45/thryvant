
"""
THRYVANT - PostgreSQL Connection
Supports local environment variables and Streamlit Cloud secrets.
"""

import os

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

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

# Explicitly use the installed psycopg2 driver.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg2://", 1
    )
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg2://", 1
    )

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
