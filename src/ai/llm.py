
"""
Local LLM connection for THRYVANT.

Uses Ollama's local HTTP API.
No paid API key is required.
"""

import os
import requests

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434",
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:1.5b",
)


def generate_response(prompt: str) -> str:
    """
    Send a prompt to the local Ollama model
    and return its generated response.
    """

    url = f"{OLLAMA_BASE_URL}/api/generate"

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 256,
            "num_ctx": 2048,
        },
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=120,
        )

        response.raise_for_status()

        result = response.json()

        return result.get("response", "").strip()

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        ) from error

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "Ollama took too long to respond."
        ) from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Ollama request failed: {error}"
        ) from error


if __name__ == "__main__":
    test_prompt = (
        "Reply with exactly: THRYVANT AI CONNECTION SUCCESSFUL"
    )

    print("Testing local Ollama connection...")
    print("Model:", OLLAMA_MODEL)

    answer = generate_response(test_prompt)

    print("\nModel response:")
    print(answer)
