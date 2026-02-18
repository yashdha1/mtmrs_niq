from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Media import Media
from colorama import Fore, Style
from src.lib.pretty_table import render_pretty_table

def fetch_media():
    print("Data from the session managers : -> " + str(SessionManager.get_stored_id()) + " " + str(SessionManager.get_stored_session()))
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data:
        return None
    db = SessionLocal()
    try:
        media = db.query(Media).order_by(Media.media_id).all()
        if not media:
            print(Fore.YELLOW + "No media found." + Style.RESET_ALL)
            return None
        render_pretty_table(media, title="All Media")
        return True
    except Exception as e:
        print(Fore.RED + f"Error fetching media: {e}" + Style.RESET_ALL)
        return None
    finally:
        db.close()


def add_media_review(m_id, rating, description): 
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data:
        return None
    db = SessionLocal()
    try:
        from src.models.Review import Review
        review = Review(user_id=data.get("user_id"), media_id=m_id, rating=rating, description=description)
        db.add(review)
        db.commit()
        db.refresh(review)
        print(Fore.GREEN + "Review added successfully." + Style.RESET_ALL)
    except Exception as e:
        print(Fore.RED + f"Error adding media review: {e}" + Style.RESET_ALL)
    finally:
        db.close()
        return True 