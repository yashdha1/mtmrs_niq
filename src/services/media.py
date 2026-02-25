import time
from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Media import Media
from src.models.Review import Review
from colorama import Fore, Style
from src.lib.pretty_table import render_pretty_table
from sqlalchemy import func
from src.lib.logger import log_user_action, log_debug, log_info, log_error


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
        log_info("media", "fetch_media", "Invalid or expired session")
        return None
    db = SessionLocal()
    try:
        media = db.query(Media).order_by(Media.media_id).all()
        if not media:
            message = "No media found."
            log_info("Media", "fetch_media", message=message )
            print(Fore.YELLOW + message + Style.RESET_ALL)
            return None
        render_pretty_table(media, title="All Media")
        log_info("Media", "fetch_media", message="Fetched all media" )
        return True
    except Exception as e:
        log_error("media", "fetch_media", f"Error fetching media: {e}", exc_info=True)
        print(Fore.RED + f"Error fetching media: {e}" + Style.RESET_ALL)
        return None
    finally:
        db.close()

def search_media(title):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        log_info("media", "search_media", "Invalid or expired session")
        print("Not a valid session! ")
        return None
    db = SessionLocal()
    try:
        media = db.query(Media).filter(Media.title.contains(title)).all()
        if not media:
            message="Mentioned media does not exists"
            log_info("Media", "search_media", message=message)
            print(Fore.YELLOW + "This Media does not exists." + Style.RESET_ALL)
            return None
        
        log_info("Media", "search_media", message="search succesful.")
        render_pretty_table(media, title="Search Results")
        return True
    except Exception as e:
        log_error("media", "search_media", f"Error searching media: {e}", exc_info=True)
        print(Fore.RED + f"Error searching media: {e}" + Style.RESET_ALL)
        return None

def get_top_rated(t, genre, limit=10):
    # default top 10 rated can take from user tho
    from src.lib.cache import check_in_cache, upload_cache
    
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if data is None:
        log_info("media", "get_top_rated", "Invalid or expired session")
        print("Invalid session ")
        return None
    
    db = SessionLocal()
    tt = t.upper()
    g = genre.upper()
    try:
        media = check_in_cache(tt, g)
        if media is not None:
            log_info("media", "get_top_rated", f"Cache hit for {tt}/{g}")
            render_pretty_table(media, title="Top Rated Media")
            return True
        else : 
            media = (
                db.query(Media)
                .filter(Media.media_type == tt, Media.genre == g)
                .order_by(Media.rating.desc())
                .limit(limit)
                .all()
            )
            if not media:
                log_info("media", "get_top_rated", f"No media found for {tt}/{g}")
                print(Fore.YELLOW + "No media found." + Style.RESET_ALL)
                return None
            
            log_info("media", "get_top_rated", f"Fetched top rated from DB and cached for {tt}/{g}")
            upload_cache(tt, g, media) # upload to the cache :->
            print("Top Rated are cached")

        print(f"Now displaying the top rated {tt} media in the {g} genre.")
        render_pretty_table(media, title="Top Rated Media")
        return True
    except Exception as e:
        log_error("media", "get_top_rated", f"Error getting top rated media: {e}", exc_info=True)
        print(Fore.RED + f"Error getting top rated media: {e}" + Style.RESET_ALL)
        return None