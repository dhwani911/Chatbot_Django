from openai import OpenAI
from django.conf import settings
client = OpenAI(api_key=settings.OPENAI_API_KEY)

def summarize_to_one_line(text):
    """Use GPT to summarize any text to a single line."""
    try:
        summary_response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "Summarize the following response into one concise sentence."},
                {"role": "user", "content": text}
            ]
        )
        return summary_response.choices[0].message.content.strip()
    except Exception as e:
        return f"Summary Error: {e}"