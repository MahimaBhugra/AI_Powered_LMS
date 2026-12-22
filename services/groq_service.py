
from functools import lru_cache

from groq import Groq

from config.settings import (
    GROQ_API_KEY,
    GROQ_MODEL
)


@lru_cache(maxsize=1)
def get_groq_client():

    return Groq(
        api_key=GROQ_API_KEY
    )


def generate_response(prompt):

    try:

        client = get_groq_client()

        response = client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an educational AI assistant. "
                        "Generate accurate and relevant responses."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.3,
            max_completion_tokens=500
        )

        return response.choices[0].message.content

    except Exception as error:

        return f"Groq API Error: {str(error)}"


def test_groq_connection():

    return generate_response(
        "Reply with exactly: "
        "Groq API connected successfully!"
    )
