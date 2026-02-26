from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Favorite import Favorite
from src.lib.database import SessionLocal
from colorama import Fore, Style
from src.models.Media import Media
from src.lib.pretty_table import render_pretty_table

def add_fav(item) : 
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data : 
        print("Session not validated.")
        return None
    
    db = SessionLocal() 
    try : 
        existing = (
            db.query(Favorite)
            .filter(Favorite.user_id == data.get("user_id"), Favorite.media_id == item)
            .first()
        ) 
        media_exist = db.query(Media).filter(Media.media_id == item).first()
        if not media_exist : 
            print(Fore.YELLOW + "Media not found!" + Style.RESET_ALL)
            return None
        if existing : 
            print(Fore.YELLOW + "Item already in favorites!" + Style.RESET_ALL)
            return None
        
        fav = Favorite(user_id=data.get("user_id"), media_id=item)
        db.add(fav)
        db.commit()
        db.refresh(fav)
        print(Fore.GREEN + "Item added to favorites successfully." + Style.RESET_ALL)
    except Exception as e : 
        print(Fore.RED + f"Error adding favorite: {e}" + Style.RESET_ALL)
    finally : 
        db.close()
    
def get_fav() : 
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data : 
        print("Session not validated.")
        return None
    
    db = SessionLocal()
    try : 
        favs = db.query(Favorite).filter(Favorite.user_id == data.get("user_id")).all()
        if not favs : 
            print(Fore.YELLOW + "No favorite items found." + Style.RESET_ALL)
            return None
        render_pretty_table(favs, title="Favorite Items")
        return True
    except Exception as e : 
        print(Fore.RED + f"Error getting favorite items: {e}" + Style.RESET_ALL)
        return None
    finally : 
        db.close()  

def recommend(m_t):
    """
        Algorithm for fetching the media :-> 
            1. get top 3 fav genre by cnt. 
            2. For each of those genres, fetch top 10 mmedia wal ishit.
            3. Exclude media the user has already favorited.
            4. Return 3 random items from that candidate list. 
    """
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data:
        print("Session not validated.")
        return None

    user_id = SessionManager.get_stored_id()
    db = SessionLocal()

    from src.models.Favorite import Favorite
    from src.models.Media import Media
    from sqlalchemy import func, desc
    import random 

    m_type = m_t.upper()

    try:
        # a. get top 3 genre for this type from user's favorites
        genre_top = (
            db.query(Media.genre, func.count(Media.genre).label("genre_count"))
            .join(Favorite, Favorite.media_id == Media.media_id)
            .filter(
                Favorite.user_id == user_id,
                Media.media_type == m_type
            )
            .group_by(Media.genre)
            .order_by(desc("genre_count"))
            .limit(3)
            .all()
        )
        if not genre_top:
            print("No favorite items found. Add favorites to get recommendations started!")
            return None

        top_genres = [g[0] for g in genre_top]

        # b. get top 10 media in each of those genres (by rating, then fav count)
        genre_media = []
        for genre in top_genres:
            media_list = (
                db.query(Media)
                .filter(
                    Media.genre == genre,
                    Media.media_type == m_type
                )
                .order_by(desc(Media.rating), desc(Media.fav))
                .limit(30)
                .all()
            )
            genre_media.extend(media_list)

        if not genre_media:
            return None

        # c. exclude media user has already favorited
        user_fav_ids = {
            fav.media_id for fav in db.query(Favorite)
            .filter(Favorite.user_id == user_id)
            .all()
        }

        fil = [
            media for media in genre_media
            if media.media_id not in user_fav_ids
        ]
        if not fil:
            print("intersection is empty rn add more fav for recommendations...")
            return None
        return random.sample(fil, min(3, len(fil)))
    except Exception as e:
        print(Fore.RED + f"Error getting RECOMMENDATION :{e}" + Style.RESET_ALL)
        return None
    finally:
        db.close()