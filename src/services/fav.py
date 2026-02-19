from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Favorite import Favorite
from src.lib.database import SessionLocal
from colorama import Fore, Style
from src.lib.pretty_table import render_pretty_table

def add_fav(item) : 
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data : 
        print("Session not validated.")
        return None
    
    db = SessionLocal() 
    try : 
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


def recommend(type) : 
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data : 
        print("Session not validated.")
        return None 
    
    # PLAN : TODO : 
    # 1. fav genre 
    # 2. genre ke top media laao like for like 5 genre 10 media each : 
    # 3. now out intersect the list jo user nein nahi dekha hai  :
    # 4. Make a list of this intersection and then return a random from this.
     