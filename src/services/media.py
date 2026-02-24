import time
from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Media import Media
from src.models.Review import Review
from colorama import Fore, Style
from src.lib.pretty_table import render_pretty_table
from sqlalchemy import func


def fetch_media():
    print(
        "Data from the session managers : -> "
        + str(SessionManager.get_stored_id())
        + " "
        + str(SessionManager.get_stored_session())
    )
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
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

def search_media(title):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        print("Not a valid session! ")
        return None
    db = SessionLocal()
    try:
        media = db.query(Media).filter(Media.title.contains(title)).all()
        if not media:
            print(Fore.YELLOW + "This Media does not exists." + Style.RESET_ALL)
            return None
        render_pretty_table(media, title="Search Results")

        return True
    except Exception as e:
        print(Fore.RED + f"Error searching media: {e}" + Style.RESET_ALL)
        return None

def get_top_rated(t, genre, limit=10):
    # default top 10 rated can take from user tho
    from src.lib.cache import check_in_cache, upload_cache
    
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if data is None:
        print("Invalid session ")
        return None
    
    db = SessionLocal()
    tt = t.upper()
    g = genre.upper()
    try:
        print("1")
        media = check_in_cache(tt, g)
        if media is not None:
            render_pretty_table(media, title="Top Rated Media")
            return True
        else : 
            
            print("2")
            media = (
                db.query(Media)
                .filter(Media.media_type == tt, Media.genre == g)
                .order_by(Media.rating.desc())
                .limit(limit)
                .all()
            )
            if not media:
                print(Fore.YELLOW + "No media found." + Style.RESET_ALL)
                return None
            
            print("3")
            upload_cache(tt, g, media) # upload to the cache :-> 
            print("Top Rated are cached")

        print(f"Now displaying the top rated {tt} media in the {g} genre.")
        render_pretty_table(media, title="Top Rated Media")
        return True
    except Exception as e:
        print(Fore.RED + f"Error getting top rated media: {e}" + Style.RESET_ALL)
        return None