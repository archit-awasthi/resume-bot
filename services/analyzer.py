from google import genai
from config.settings import GEMINI_API_KEY

if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None

def analyze(resume_text, jd_text):
    if not client:
        return "Error: Gemini API key missing."
        
    prompt = """
    Compare resume with job description.
    Give:
    - Score out of 100
    - Missing skills
    - Suggestions
    """

    content = f"{prompt}\n\nResume:\n{resume_text}\n\nJob Description:\n{jd_text}"

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=content
    )
    return response.text