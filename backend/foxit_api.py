import base64, json, requests
import mimetypes
from dotenv import find_dotenv, load_dotenv
from os import environ as env
import os

ENV_FILE = find_dotenv()
if ENV_FILE:
    load_dotenv(ENV_FILE)

FILE_PATH = "cover_letter_template/005_template.docx"

DG_CLIENT_ID = env.get('FOXIT_DG_CLIENT_ID')
DG_CLIENT_SECRET = env.get('FOXIT_DG_CLIENT_SECRET')
PS_CLIENT_ID = env.get('FOXIT_PS_CLIENT_ID')
PS_CLIENT_SECRET = env.get('FOXIT_PS_CLIENT_SECRET')
        
def get_template_base64():
    with open(FILE_PATH, "rb") as file:
        return base64.b64encode(file.read()).decode("utf-8")
    
def generate_document(body):
    """
    Call Foxit Document Generation API and return raw PDF bytes.

    Args:
        body (dict): Key/value pairs to merge into the PDF template

    Returns:
        bytes | None: PDF bytes on success, None on failure
    """
    try:
        url = "https://na1.fusion.foxit.com/document-generation/api/GenerateDocumentBase64"

        template_b64 = get_template_base64()
        
        if not template_b64:
            print("Failed to get template base64")
            return None
                
        payload = json.dumps({
            "outputFormat": "pdf",
            "documentValues": body or {},
            "base64FileString": template_b64,
        })


        headers = {
            'client_id': DG_CLIENT_ID,
            'client_secret': DG_CLIENT_SECRET,
            'Content-Type': 'application/json'
        }

        response = requests.post(url, headers=headers, data=payload, timeout=30)
        print(f"Foxit HTTP status: {response.status_code}")

        if not response.ok:
            # Log the first part of the body for diagnostics
            print(f"Foxit error body: {response.text}")
            return None

        # Parse JSON safely
        try:
            resp_json = response.json()
        except Exception:
            # Sometimes Foxit may return non-JSON error bodies
            print("Foxit response was not valid JSON")
            return None

        # Extract base64FileString from response
        b64_value = resp_json.get("base64FileString")

        if not b64_value:
            print(f"Foxit JSON did not include a known base64 field. Keys: {list(resp_json.keys()) if isinstance(resp_json, dict) else type(resp_json)}")
            return None

        try:
            pdf_bytes = base64.b64decode(b64_value)
            return pdf_bytes
        except Exception as e:
            print(f"Failed to decode base64 PDF: {e}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Foxit request error: {e}")
        return None

def compress_pdf(file_path: str):
    """
    Compress a PDF file.
    """
    upload_resp_json = upload_document_file(file_path)
    
    if not upload_resp_json:
        return None
    document_id = upload_resp_json.get("documentId")
    
    if not document_id:
        return None
    
    start_compression_resp_json = start_compression_task(document_id)
    
    if not start_compression_resp_json:
        return None
    task_id = start_compression_resp_json.get("taskId")
    
    if not task_id:
        return None
    
    poll_task_resp_json = poll_task_until_complete(task_id)
    
    if not poll_task_resp_json:
        return None
    result_document_id = poll_task_resp_json.get("result_document_id")
    
    if not result_document_id:
        return None
    
    return result_document_id
    
def upload_document_file(file_name: str):
    try:
        url = "https://na1.fusion.foxit.com/pdf-services/api/documents/upload"

        if not os.path.isfile(f"generated_cover_letters/{file_name}"):
            print(f"File not found for upload: {file_name}")
            return None

        print(f"Foxit upload document file: {file_name}")
        guessed_mime, _ = mimetypes.guess_type(file_name)
        content_type = guessed_mime or 'application/pdf'
        print(f"Detected file Content-Type: {content_type}")
        headers = {
            'client_id': PS_CLIENT_ID,
            'client_secret': PS_CLIENT_SECRET,
            'Content-Type': 'application/json',
        }

        files = {
            'file': (file_name, open(f'generated_cover_letters/{file_name}', 'rb'), 'application/pdf')
        }
        
        response = requests.post(url, headers=headers, files=files, timeout=120)

        if not response.ok:
            print(f"Foxit upload failed HTTP {response.status_code}: {response.text[:500]}")
            return None

        try:
            return response.json()
        except Exception:
            print("Foxit upload response was not valid JSON")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Foxit upload request error: {e}")
        return None
    except Exception as e:
        print(f"Foxit upload unexpected error: {e}")
        return None
    
def start_compression_task(document_id: str):
    try:
        url = "https://na1.fusion.foxit.com/pdf-services/api/documents/modify/pdf-compress"

        headers = {
            'client_id': PS_CLIENT_ID,
            'client_secret': PS_CLIENT_SECRET,
        }
        
        payload = json.dumps({
            "documentId": document_id,
            "compressionLevel": "LOW"
        })

        response = requests.post(url, headers=headers, data=payload, timeout=60)

        if not response.ok:
            print(f"Foxit upload failed HTTP {response.status_code}: {response.text[:500]}")
            return None

        try:
            return response.json()
        except Exception:
            print("Foxit initiate compression task response was not valid JSON")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Foxit initiate compression task request error: {e}")
        return None
    except Exception as e:
        print(f"Foxit initiate compression task unexpected error: {e}")
        return None
    
def get_task_status(task_id: str):
    try:
        url = f"https://na1.fusion.foxit.com/pdf-services/api/tasks/{task_id}"

        payload = {}
        headers = {
            'client_id': PS_CLIENT_ID,
            'client_secret': PS_CLIENT_SECRET,
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        if not response.ok:
            print(f"Foxit get task status failed HTTP {response.status_code}: {response.text[:500]}")
            return None

        try:
            return response.json()
        except Exception:
            print("Foxit get task status response was not valid JSON")
            return None
    
    except requests.exceptions.RequestException as e:
        print(f"Foxit get task status request error: {e}")
        return None

def poll_task_until_complete(task_id: str, timeout_seconds: int = 180, poll_interval_seconds: int = 3, show_progress: bool = False):
    """
    Poll a Foxit PDF Services task until it reaches COMPLETED or FAILED.

    Returns:
        dict: { "state": str, "progress": int, "result_document_id": str | None }
    """
    import time

    deadline = time.time() + timeout_seconds
    last_progress = None

    while time.time() < deadline:
        status = get_task_status(task_id)
        if not status:
            if show_progress:
                print("Failed to get task status; will retry...")
            time.sleep(poll_interval_seconds)
            continue

        state = status.get("state") or status.get("taskState")
        progress = status.get("progress") or status.get("progressPercent")
        result_document_id = (
            status.get("resultDocumentId")
            or (status.get("result") or {}).get("documentId")
            or (status.get("result") or {}).get("resultDocumentId")
        )

        if progress is not None and progress != last_progress:
            if show_progress:
                print(f"Task {task_id} state={state} progress={progress}%")
            last_progress = progress

        if state in ("COMPLETED", "FAILED"):
            return {
                "state": state,
                "progress": progress,
                "result_document_id": result_document_id,
            }

        time.sleep(poll_interval_seconds)

    return {"state": "TIMEOUT", "progress": last_progress, "result_document_id": None}

def download_document(document_id: str, title: str):
    """
    Download a document by its Foxit PDF Services documentId.

    Returns:
        bytes | None: The file bytes on success, None otherwise
    """
    try:
        url = f"https://na1.fusion.foxit.com/pdf-services/api/documents/{document_id}/download?filename=cover_letter_{title}"
        headers = {
            'client_id': PS_CLIENT_ID,
            'client_secret': PS_CLIENT_SECRET,
        }
        resp = requests.get(url, headers=headers, timeout=120)
        if not resp.ok:
            print(f"Foxit download failed HTTP {resp.status_code}: {resp.text[:300]}")
            return None
        
        print(f"Foxit download response: {resp.status_code}")
        return resp.content
    except requests.exceptions.RequestException as e:
        print(f"Foxit download request error: {e}")
        return None
    except Exception as e:
        print(f"Foxit download unexpected error: {e}")
        return None
    