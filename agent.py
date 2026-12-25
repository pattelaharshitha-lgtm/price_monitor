import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def analyze_change(title: str, old_price: str, new_price: str) -> str:
    prompt = f"""
    Product: {title}
    Previous price: {old_price}
    Current price: {new_price}

    Reply in 3 short lines for a store owner:
    1. What changed
    2. Exact price difference
    3. Action tip (ignore or react)
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text


if __name__ == "__main__":
    print(analyze_change("A Light in the Attic", "£51.77", "£45.00"))