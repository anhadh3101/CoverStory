import os, uuid
from dotenv import load_dotenv

from models import Chat, SessionLocal, User

load_dotenv()

def create_thread() -> str:
    thread_id = str(uuid.uuid4())
    return thread_id

def get_user_id(email: str) -> int:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        return user.id
    except Exception as e:
        print(f"Error in get_user_id: {str(e)}")
        return None
    finally:
        db.close()

def get_chats_for_user(email: str):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        user_id = user.id
        if not user_id:
            return None
        chats = db.query(Chat).filter(Chat.user_id == get_user_id(email)).all()
        return chats
    except Exception as e:
        print(f"Error in get_chats_for_user: {str(e)}")
        return None
    finally:
        db.close()

"""
    Save a user by email to the database.
    Returns the user object if successful, None if error.
    
    Args:
        email (str): User's email address
        
    Returns:
        dict: {
            "success": bool,
            "user": User object or None,
            "action": str ("created" or "exists"),
            "error": str or None
        }
    """
def save_user_by_email(email):
    db = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        
        if existing_user:
            print(f"User already exists: {email}")
            return {
                "success": True,
                "user": existing_user,
                "action": "exists",
                "error": None
            }
        else:
            # Create new user
            new_user = User(email=email)
            db.add(new_user)
            db.commit()
            db.refresh(new_user)  # Get the generated ID
            print(f"Created new user: {email} with ID: {new_user.id}")
            return {
                "success": True,
                "user": new_user,
                "action": "created",
                "error": None
            }
            
    except Exception as e:
        db.rollback()
        print(f"Database error in save_user_by_email: {str(e)}")
        return {
            "success": False,
            "user": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()
       
def create_new_chat(email: str, title: str, job_description: str):
    db = SessionLocal()
    try:
        user_id = get_user_id(email) # Get the user ID from the email
        tid = create_thread() # Generate a new thread ID
        # Create a new chat
        new_chat = Chat(
            thread_id=tid,
            user_id=user_id,
            title=title, 
            job_description=job_description, 
        )
        db.add(new_chat)
        db.commit()
        db.refresh(new_chat)
        print(f"Created new chat for user: {email} with ID: {new_chat.id}")
        return {
                "success": True,
                "chat": new_chat,
                "action": "created",
                "error": None
            }
    except Exception as e:
        db.rollback()
        print(f"Database error in save_user_by_email: {str(e)}")
        return {
            "success": False,
            "chat": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()

def get_chat(thread_id: str):
    db = SessionLocal()
    try:
        chat = db.query(Chat).filter(Chat.thread_id == thread_id).first()
        return {
                "success": True,
                "chat": chat,
                "action": "created",
                "error": None
            }
    except Exception as e:
        print(f"Error in get_chat: {str(e)}")
        return {
            "success": False,
            "chat": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()
        
def update_chat(thread_id: str, title: str, job_description: str, cover_letter: str):
    db = SessionLocal()
    try:
        chat = db.query(Chat).filter(Chat.thread_id == thread_id).first()
        
        if not chat:
            print(f"Chat not found for thread_id: {thread_id}")
            return {
                "success": False,
                "chat": None,
                "action": None,
                "error": f"Chat not found for thread_id: {thread_id}"
            }
        
        chat.title = title
        chat.job_description = job_description
        chat.response = cover_letter
        db.commit()
        db.refresh(chat)
        print(f"Successfully updated chat for thread_id: {thread_id}")
        return {
            "success": True,
            "chat": chat,
            "action": "updated",
            "error": None
        }
    except Exception as e:
        db.rollback()
        print(f"Database error in update_chat: {str(e)}")
        return {
            "success": False,
            "chat": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()

def update_user_resume(email: str, resume_filename: str):
    """
    Update the resume filename for a user.
    
    Args:
        email (str): User's email address
        resume_filename (str): Name of the resume file
        
    Returns:
        dict: {
            "success": bool,
            "user": User object or None,
            "action": str ("updated" or "not_found"),
            "error": str or None
        }
    """
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"User not found for email: {email}")
            return {
                "success": False,
                "user": None,
                "action": "not_found",
                "error": f"User not found for email: {email}"
            }
        
        user.resume = resume_filename
        db.commit()
        db.refresh(user)
        
        print(f"Successfully updated resume for user: {email}")
        return {
            "success": True,
            "user": user,
            "action": "updated",
            "error": None
        }
        
    except Exception as e:
        db.rollback()
        print(f"Database error in update_user_resume: {str(e)}")
        return {
            "success": False,
            "user": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()

def get_user_resume(email: str):
    """
    Get the resume filename for a user.
    
    Args:
        email (str): User's email address
        
    Returns:
        dict: {
            "success": bool,
            "resume": str or None,
            "action": str ("found" or "not_found"),
            "error": str or None
        }
    """
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"User not found for email: {email}")
            return {
                "success": False,
                "resume": None,
                "action": "not_found",
                "error": f"User not found for email: {email}"
            }
        
        if not user.resume:
            print(f"No resume found for user: {email}")
            return {
                "success": True,
                "resume": None,
                "action": "not_found",
                "error": None
            }
        
        print(f"Found resume for user {email}: {user.resume}")
        return {
            "success": True,
            "resume": user.resume,
            "action": "found",
            "error": None
        }
        
    except Exception as e:
        print(f"Database error in get_user_resume: {str(e)}")
        return {
            "success": False,
            "resume": None,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()

def delete_chat(thread_id: str):
    """
    Delete a chat by thread_id.
    
    Args:
        thread_id (str): The thread ID of the chat to delete
        
    Returns:
        dict: {
            "success": bool,
            "action": str or None,
            "error": str or None
        }
    """
    db = SessionLocal()
    try:
        chat = db.query(Chat).filter(Chat.thread_id == thread_id).first()
        
        if not chat:
            return {
                "success": False,
                "action": None,
                "error": "Chat not found"
            }
        
        db.delete(chat)
        db.commit()
        
        return {
            "success": True,
            "action": "deleted",
            "error": None
        }
        
    except Exception as e:
        print(f"Database error in delete_chat: {str(e)}")
        db.rollback()
        return {
            "success": False,
            "action": None,
            "error": str(e)
        }
    finally:
        db.close()

