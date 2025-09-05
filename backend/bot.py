from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

import os
import dotenv
import io
import PyPDF2

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text content from PDF bytes.
    
    Args:
        pdf_bytes (bytes): Raw PDF file content
        
    Returns:
        str: Extracted text content
    """
    try:        
        # Create PDF reader from bytes
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        
        # Extract text from all pages
        resume_text = ""
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                if page_text.strip():  # Only add non-empty pages
                    resume_text += page_text + "\n"
            except Exception as e:
                print(f"Warning: Could not extract text from page {page_num + 1}: {str(e)}")
                continue
        
        if not resume_text.strip():
            raise ValueError("No text could be extracted from the PDF")
        
        return resume_text.strip()
        
    except ImportError:
        raise ImportError("PyPDF2 library not installed. Please install it with: pip install PyPDF2")
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")

def _build_cover_letter_body_chain(model_name: str = "gpt-4o-mini", temperature: float = 0.3):
    system_msg = (
        "You are an expert career writer. Given a resume and a job description, write ONLY the body "
        "paragraphs of a tailored cover letter. Do not include a greeting, opening hook, or closing paragraph. "
        "Focus on 2–3 concise body paragraphs that connect the resume's experience to the job description."
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_msg),
            (
                "user",
                "RESUME:\n{resume_text}\n\n"
                "JOB DESCRIPTION:\n{jd_text}\n\n"
                "USER PROMPT:\n{user_prompt}\n\n"
                "Write ONLY the body paragraphs of the cover letter. Do not add any greeting, intro, or closing."
            ),
        ]
    )

    llm = ChatOpenAI(model=model_name, temperature=temperature)
    return prompt | llm | StrOutputParser()

def generate_cover_letter(resume_bytes: bytes, job_description: str, prompt: str):
    resume_text = extract_text_from_pdf(resume_bytes)

    MAX_CHARS = 40_000
    resume_text = (resume_text or "")[:MAX_CHARS]
    jd_text = (job_description or "")[:MAX_CHARS]
    user_prompt = (prompt or "")[:5_000]

    try:
        print("Generating cover letter body...")
        chain = _build_cover_letter_body_chain(model_name="gpt-4o-mini", temperature=0.3)
        result = chain.invoke(
            {"resume_text": resume_text, "jd_text": jd_text, "user_prompt": user_prompt}
        )
        
        return {
            "success": True,
            "data": result,  # <-- only the body paragraphs
            "error": None,
        }
    except Exception as e:
        return {
            "success": False,
            "data": "Failed to generate cover letter body",
            "error": str(e),
        }

def _build_cover_letter_update_chain(model_name: str = "gpt-4o-mini", temperature: float = 0.3):
    system_msg = (
        "You are an expert career writer. Given an existing cover letter and a user's refinement request, "
        "update the cover letter to incorporate the requested changes while maintaining professional tone and "
        "structure. Return ONLY the updated body paragraphs of the cover letter."
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_msg),
            (
                "user",
                "CURRENT COVER LETTER:\n{current_letter}\n\n"
                "USER REFINEMENT REQUEST:\n{user_prompt}\n\n"
                "Please update the cover letter based on the user's request. Return ONLY the updated body paragraphs."
            ),
        ]
    )

    llm = ChatOpenAI(model=model_name, temperature=temperature)
    return prompt | llm | StrOutputParser()

def update_cover_letter(resume_bytes: bytes, response: str, prompt: str):
    """
    Update an existing cover letter based on user feedback.
    
    Args:
        resume_bytes (bytes): Raw PDF file content (not used)
        response (str): Current cover letter content
        prompt (str): User's refinement request
        
    Returns:
        dict: Result with updated cover letter or error
    """
    try:
        # Limit input sizes to prevent token overflow
        MAX_CHARS = 40_000
        current_letter = (response or "")[:MAX_CHARS]
        user_prompt = (prompt or "")[:5_000]
        
        print("Updating cover letter based on user feedback...")
        chain = _build_cover_letter_update_chain(model_name="gpt-4o-mini", temperature=0.3)
        updated_letter = chain.invoke(
            {
                "current_letter": current_letter,
                "user_prompt": user_prompt
            }
        )
        
        return {
            "success": True,
            "data": updated_letter,
            "error": None
        }
        
    except Exception as e:
        print(f"Error updating cover letter: {str(e)}")
        return {
            "success": False,
            "data": response,  # Return original if update fails
            "error": str(e)
        }