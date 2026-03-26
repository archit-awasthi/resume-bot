from google import genai
from config.settings import GEMINI_API_KEY

if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None

def rewrite_resume(resume_text, jd_text):
    if not client:
        return "Error: Gemini API key missing."
        
    prompt = """
    Rewrite the provided resume to match the job description.
    Make it ATS friendly.
    IMPORTANT: Provide the output strictly as beautifully formatted Markdown, ready to be converted into a PDF document.
    Use appropriate headings (#, ##), bullet points (-), and bold text (**) to make it look professional and clean.
    Do not include any intro or outro conversational text, return ONLY the markdown resume itself.
    """

    content = f"{prompt}\n\nResume:\n{resume_text}\n\nJob Description:\n{jd_text}"

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=content
    )
    return response.text