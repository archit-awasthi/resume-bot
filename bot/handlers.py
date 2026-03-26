from telegram import Update
from telegram.ext import ContextTypes

from services.parser import extract_text
from services.analyzer import analyze
from services.rewriter import rewrite_resume
from services.generator import create_pdf, create_docx

from config.settings import UPLOAD_DIR, GEMINI_API_KEY
from google import genai
import os

if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None

user_files = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Resume Bot! 🚀\n\n"
        "Please upload your Resume (PDF/DOCX) first, and then upload the Job Description.\n"
        "I will analyze how well your resume matches the job description and rewrite it to be ATS-friendly!"
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not client:
        await update.message.reply_text("I need my GEMINI_API_KEY in the .env file to chat!")
        return

    processing_msg = await update.message.reply_text("Thinking... 🤔")

    try:
        content = f"You are a helpful Resume & Career Assistant bot. Answer the user's career/resume questions. Keep it brief. Remind them that they can upload a Resume (PDF/DOCX) and then a Job Description (PDF/DOCX) to get a rewritten ATS-friendly resume.\n\nUser: {user_text}"
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=content
        )
        await processing_msg.edit_text(response.text)
    except Exception as e:
        await processing_msg.edit_text(f"Oops! Something went wrong: {e}")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    file = await update.message.document.get_file()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, f"{user_id}_{update.message.document.file_name}")
    await file.download_to_drive(file_path)

    if user_id not in user_files:
        user_files[user_id] = []

    user_files[user_id].append(file_path)

    if len(user_files[user_id]) == 1:
        await update.message.reply_text("Resume received. Now upload Job Description.")
    
    elif len(user_files[user_id]) == 2:
        await update.message.reply_text("Processing... ⏳")

        resume_file, jd_file = user_files[user_id]

        resume_text = extract_text(resume_file)
        jd_text = extract_text(jd_file)

        analysis = analyze(resume_text, jd_text)
        improved_resume = rewrite_resume(resume_text, jd_text)

        pdf_file = create_pdf(improved_resume, user_id)
        docx_file = create_docx(improved_resume, user_id)

        # Telegram message length limit is 4096. Split the analysis if needed.
        for i in range(0, len(analysis), 4000):
            await update.message.reply_text(analysis[i:i+4000])

        with open(pdf_file, "rb") as doc:
            await update.message.reply_document(doc, filename="Updated_Resume.pdf")
            
        with open(docx_file, "rb") as doc:
            await update.message.reply_document(doc, filename="Updated_Resume.docx")

        user_files[user_id] = []