from os import environ as env
import os
import base64
from dotenv import find_dotenv, load_dotenv
from datetime import datetime
import boto3, botocore
from flask import Flask, request, jsonify, Response
from flask_cors import CORS

from authentice import requires_auth
from db_ops import save_user_by_email, create_new_chat, get_chat, update_chat, get_chats_for_user, update_user_resume, get_user_resume, delete_chat
from bot import generate_cover_letter, update_cover_letter
from foxit_api import generate_document, compress_pdf, download_document

ENV_FILE = find_dotenv()
if ENV_FILE:
    load_dotenv(ENV_FILE)
    
app = Flask(__name__)
app.secret_key = env.get("APP_SECRET_KEY")

CORS(
    app,
    origins=["http://localhost:3000"],
    supports_credentials=False,  # set True only if you actually use cookies/Authorization
)

s3 = boto3.client(
    "s3",
    aws_access_key_id=env.get('AWS_ACCESS_KEY'),
    aws_secret_access_key=env.get('AWS_SECRET_ACCESS_KEY')
)

# # Initialize database tables
# create_tables()
    
# Route to test the health of the server and receive email data
@app.route('/', methods=['GET'])
def index():
    return "Server is running!"

# Private route (auth required)
@app.route("/authenticationTest")
@requires_auth
def private():
    payload = request.jwt_payload  # comes from the decorator
    return jsonify({
        "message": "This is a private endpoint. You are authenticated!",
        "sub": payload["sub"],               # Auth0 user id
        "email": payload.get("email", None)  # may be None if not included in token
    })
    
@app.route('/registerNewUser', methods=['POST'])
def register_new_user():
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Extract email from params (as per the axios request format)
        params = data.get('params', {})
        email = params.get('email')
        
        if not email:
            return jsonify({"error": "Email not provided in params"}), 400
        
        print(f"Registering new user with email: {email}")
        
        # Use the helper function to save user
        result = save_user_by_email(email)
        
        if result["success"]:
            return jsonify({
                "success": True,
                "message": "User processed successfully",
                "email": email,
                "user_id": result["user"].id,
                "action": result["action"]
            })
        else:
            return jsonify({
                "success": False,
                "error": f"Failed to save user: {result['error']}"
            }), 500
        
    except Exception as e:
        print(f"General error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Failed to process request: {str(e)}"
        }), 500

"""
Analyze job description using LangChain and return the results. Also save the chat in the database for storing 
history of the chats.
"""
@app.route('/api/generateLetter', methods=['POST'])
@requires_auth
def generate_letter():
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        tid = data.get('thread_id')
        email = data.get('email')
        title = data.get('title')
        job_description = data.get('job_description')
        chat_prompt = data.get('chat_prompt')
        
        # If tid is None, then this is a new conversation otherwise it is a continuation of a previous one
        if tid:
            # Get the chat metadata
            chat_metadata = get_chat(tid)
        else:
            # Create new chat
            chat_metadata = create_new_chat(
                email=email,
                title=title,
                job_description=job_description,
            )
            
        # Check if the chat was returned or not
        if not chat_metadata.get('success'):
            return jsonify({"error": "Failed to create or retrieve chat"}), 400
        
        # Generate cover letter
        chat = chat_metadata.get('chat')
        
        # Get resume from S3
        resume_result = get_resume_from_s3(email)
        if not resume_result.get('success'):
            return jsonify({"error": f"Failed to retrieve resume: {resume_result.get('error')}"}), 400
        
        resume_content = resume_result.get('content')
        
        cover_letter_metadata = None
        if tid:
            # Generate cover letter with response and prompt to continue the conversation
            cover_letter_metadata = update_cover_letter(resume_content, chat.response, chat_prompt)
        else:
            # Generate cover letter from resume, job description and prompt to start a new conversation
            cover_letter_metadata = generate_cover_letter(resume_content, chat.job_description, chat_prompt)
                
        if not cover_letter_metadata.get('success'):
            return jsonify({"error": "Failed to generate cover letter"}), 400
        
        cover_letter = cover_letter_metadata.get('data')
        print(f"Cover letter: {cover_letter}")
        
        # Save the cover letter to the database
        res = update_chat(thread_id=chat.thread_id, title=title, job_description=job_description, cover_letter=cover_letter)
        
        if not res.get('success'):
            if not tid:
                # Delete the chat if it was a new one
                delete_chat(chat.thread_id)
            return jsonify({"error": "Failed to save cover letter"}), 400
        
        return jsonify({
            "success": True,
            "message": "Job analysis completed successfully",
            "data": cover_letter
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Analysis failed: {str(e)}"
        }), 500

# Route to handle resume upload to S3
@app.route('/api/uploadResume', methods=['POST'])
def upload_resume():
    try:
        # Get the uploaded file and email from the request
        if 'resume' not in request.files:
            return jsonify({
                "success": False,
                "error": "No resume file provided"
            }), 400
        
        file = request.files['resume']
        email = request.form.get('email')
        
        if not email:
            return jsonify({
                "success": False,
                "error": "User email is required"
            }), 400
        
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400
        
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({
                "success": False,
                "error": "Only PDF files are allowed"
            }), 400
        
        # Get S3 bucket name from environment
        bucket_name = env.get('AWS_BUCKET_NAME')
        if not bucket_name:
            return jsonify({
                "success": False,
                "error": "S3 bucket not configured"
            }), 500
        
        
        safe_email = email.replace('@', '_').replace('.', '_')
        s3_key = f"resumes/{safe_email}/{file.filename}"
        
        # Upload file to S3
        s3.upload_fileobj(
            file,
            bucket_name,
            s3_key,
            ExtraArgs={'ContentType': 'application/pdf'}
        )
        
        # Generate S3 URL
        s3_url = f"https://{bucket_name}.s3.amazonaws.com/{s3_key}"
        
        # Store the resume filename in the database
        db_result = update_user_resume(email, file.filename)
        
        if not db_result.get('success'):
            print(f"Warning: Failed to update resume in database: {db_result.get('error')}")
            # Continue with success response since S3 upload was successful
        
        return jsonify({
            "success": True,
            "message": "Resume uploaded successfully",
            "data": {
                "filename": file.filename,
                "email": email,
                "s3_key": s3_key,
                "s3_url": s3_url,
                "upload_timestamp": datetime.now().isoformat(),
                "db_updated": db_result.get('success', False)
            }
        })
        
    except botocore.exceptions.ClientError as e:
        return jsonify({
            "success": False,
            "error": f"S3 upload failed: {str(e)}"
        }), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Upload failed: {str(e)}"
        }), 500

@app.route('/api/chats', methods=['GET'])
@requires_auth
def get_chats():
    try:
        email = request.args.get('email')
        
        if not email:
            return jsonify({"error": "Email parameter is required"}), 400
        
        chats = get_chats_for_user(email)
        
        if chats is None:
            return jsonify({"error": "Failed to retrieve chats"}), 500
        
        # Convert chats to list of dictionaries for JSON serialization
        chats_data = []
        for chat in chats:
            chats_data.append({
                "id": chat.id,
                "thread_id": str(chat.thread_id),
                "title": chat.title,
                "created_at": chat.created_at.isoformat() if chat.created_at else None,
                "updated_at": chat.updated_at.isoformat() if chat.updated_at else None,
                "latest_response": chat.response
            })
        
        return jsonify({
            "success": True, 
            "chats": chats_data
        })
        
    except Exception as e:
        print(f"Error in get_chats: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Failed to retrieve chats: {str(e)}"
        }), 500

@app.route('/api/chat/<thread_id>', methods=['GET'])
@requires_auth
def get_chat_details(thread_id):
    try:
        if not thread_id:
            return jsonify({"error": "Thread ID is required"}), 400
        
        chat_metadata = get_chat(thread_id)
        
        if not chat_metadata.get('success'):
            return jsonify({"error": "Chat not found"}), 404
        
        chat = chat_metadata.get('chat')
        if not chat:
            return jsonify({"error": "Chat data not available"}), 404
        
        # Convert chat to dictionary for JSON serialization
        chat_data = {
            "id": chat.id,
            "thread_id": str(chat.thread_id),
            "title": chat.title,
            "job_description": chat.job_description,
            "response": chat.response,
            "created_at": chat.created_at.isoformat() if chat.created_at else None,
            "updated_at": chat.updated_at.isoformat() if chat.updated_at else None
        }
        
        return jsonify({
            "success": True,
            "chat": chat_data
        })
        
    except Exception as e:
        print(f"Error in get_chat_details: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Failed to retrieve chat details: {str(e)}"
        }), 500

@app.route('/api/user/resume', methods=['GET'])
@requires_auth
def get_user_resume_endpoint():
    try:
        email = request.args.get('email')
        
        if not email:
            return jsonify({"error": "Email parameter is required"}), 400
        
        result = get_user_resume(email)
        
        if not result.get('success'):
            return jsonify({
                "success": False,
                "error": result.get('error', 'Failed to retrieve resume')
            }), 500
        
        return jsonify({
            "success": True,
            "resume": result.get('resume'),
            "has_resume": result.get('action') == 'found'
        })
        
    except Exception as e:
        print(f"Error in get_user_resume_endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Failed to retrieve resume: {str(e)}"
        }), 500

def get_resume_from_s3(email: str):
    """
    Helper function to get resume content from S3.
    
    Args:
        email (str): User's email address
        
    Returns:
        dict: {
            "success": bool,
            "content": bytes or None,
            "error": str or None
        }
    """
    try:
        # First get the resume filename from database
        db_result = get_user_resume(email)
        if not db_result.get('success'):
            return {
                "success": False,
                "content": None,
                "error": db_result.get('error', 'Failed to retrieve resume info')
            }
        
        if not db_result.get('resume'):
            return {
                "success": False,
                "content": None,
                "error": "No resume found for this user"
            }
        
        resume_filename = db_result.get('resume')
        
        # Get S3 bucket name from environment
        bucket_name = env.get('AWS_BUCKET_NAME')
        if not bucket_name:
            return {
                "success": False,
                "content": None,
                "error": "S3 bucket not configured"
            }
        
        # Construct S3 key
        safe_email = email.replace('@', '_').replace('.', '_')
        s3_key = f"resumes/{safe_email}/{resume_filename}"
        
        # Download file from S3
        response = s3.get_object(Bucket=bucket_name, Key=s3_key)
        file_content = response['Body'].read()
        
        return {
            "success": True,
            "content": file_content,
            "error": None
        }
        
    except botocore.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NoSuchKey':
            return {
                "success": False,
                "content": None,
                "error": "Resume file not found in storage"
            }
        else:
            return {
                "success": False,
                "content": None,
                "error": f"S3 download failed: {str(e)}"
            }
    except Exception as e:
        return {
            "success": False,
            "content": None,
            "error": f"Failed to download resume: {str(e)}"
        }
        
@app.route('/api/generatePDF', methods=['POST'])
@requires_auth
def generate_pdf():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Extract all the fields sent from frontend
        cover_letter = data.get('cover_letter', '')
        
        sender_name = data.get('sender_name', '')
        sender_address = data.get('sender_address', '')
        sender_email = data.get('sender_email', '')
        
        receiver_name = data.get('receiver_name', '')
        receiver_title = data.get('receiver_title', '')
        receiver_address = data.get('receiver_address', '')
        
        job_title = data.get('job_title', '')
        job_description = data.get('job_description', '')
        email = data.get('email', '')
        
        # Validate required fields
        if not cover_letter.strip():
            return jsonify({"error": "Cover letter content is required"}), 400
        
        if not sender_name.strip() or not sender_email.strip():
            return jsonify({"error": "Sender name and email are required"}), 400
        
        print(f"Generating PDF for user: {email}")
        print(f"Job title: {job_title}")
        print(f"Sender: {sender_name} ({sender_email})")
        print(f"Receiver: {receiver_name} ({receiver_title})")
        
        # TODO: Here you would integrate with Foxit API to generate the PDF
        # For now, we'll create a simple response structure
        # You can replace this with actual Foxit API integration
        
        try:
            # Call Foxit API to generate document
            # This would need to be implemented based on your Foxit API requirements
            # foxit_response = generate_document()
            
            # For now, create a mock PDF response
            # In a real implementation, you would:
            # 1. Create a PDF template with the provided data
            # 2. Use Foxit API to generate the PDF
            # 3. Return the PDF as a file response
            body = {
                "SenderName": sender_name,
                "SenderEmail": sender_email,
                "SenderAddress": sender_address,
                "ReceiverName": receiver_name,
                "ReceiverTitle": receiver_title,
                "ReceiverAddress": receiver_address,
                "Body": cover_letter
            }
                        
            pdf_bytes = generate_document(body)
            
            if not pdf_bytes:
                return jsonify({
                    "error": "Failed to generate PDF"
                }), 500
            
            """
            # Save locally, upload to Foxit, then delete local file
            local_dir = os.path.join(os.getcwd(), 'generated_cover_letters')
            try:
                os.makedirs(local_dir, exist_ok=True)
            except Exception as mk_err:
                print(f"Warning: could not ensure local dir: {str(mk_err)}")

            safe_email = (email or "user").replace('@', '_').replace('.', '_')
            sanitized_title = (job_title or "cover_letter").strip().replace(' ', '_')
            local_filename = f"{sanitized_title}_{safe_email}.pdf"
            local_path = os.path.join(local_dir, local_filename)

            try:
                with open(local_path, 'wb') as f:
                    f.write(pdf_bytes)
                result_document_id = compress_pdf(local_filename)
                print(f"Foxit file compress PDF response: {result_document_id}")
            except Exception as up_err:
                print(f"Warning: failed to upload file to Foxit: {str(up_err)}")
            finally:
                try:
                    if os.path.exists(local_path):
                        # os.remove(local_path)
                        pass
                except Exception as rm_err:
                    print(f"Warning: failed to delete local file: {str(rm_err)}")

            if not result_document_id:
                return jsonify({
                    "error": "Failed to compress PDF"
                }), 500
            
            pdf_bytes = download_document(result_document_id, job_title)
            """
            
            return Response(
                pdf_bytes,
                mimetype='application/pdf',
                headers={
                    'Content-Disposition': f'attachment; filename=cover_letter_{job_title.replace(" ", "_")}.pdf'
                }
            )
        except Exception as foxit_error:
            print(f"Foxit API error: {str(foxit_error)}")
            return jsonify({
                "error": f"Failed to generate PDF: {str(foxit_error)}"
            }), 500
        
    except Exception as e:
        print(f"Error in generate_pdf: {str(e)}")
        return jsonify({
            "error": f"PDF generation failed: {str(e)}"
        }), 500

if __name__ == '__main__':
    print("Starting server on http://127.0.0.1:5050")
    app.run(debug=True, host='0.0.0.0', port=5050)