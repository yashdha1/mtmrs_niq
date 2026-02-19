from src.lib import pretty_table
from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Review import Review
from sqlalchemy.orm import joinedload
from colorama import Fore, Style
from prettytable import PrettyTable
 
def fetch_my_review():
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data:
        print("Not a valid session!")
        return None

    db = SessionLocal()
    try:
        reviews = (
            db.query(Review)
            .options(joinedload(Review.media_rel))  # Load related Media
            .filter(Review.user_id == data.get("user_id"))
            .all()
        )

        if not reviews:
            print(Fore.YELLOW + "No reviews found." + Style.RESET_ALL)
            return None 

        print("now displaying them...")

        table_data = []
        for review in reviews:
            media = review.media_rel
            table_data.append({
                "Media Title": media.title if media else "N/A",
                "Creator": media.creator if media else "N/A",
                "Media Type": media.media_type.value if media else "N/A",
                "Genre": media.genre if media else "N/A",
                "Rating": review.rating,
                "Your Review": review.description or "",
                "Created At": review.created_at.strftime("%Y-%m-%d")
            })
        
        print("fetched and now beautifying them...")
 
        table = PrettyTable()
        table.field_names = list(table_data[0].keys())
        for row in table_data:
            table.add_row([row[k] for k in table.field_names])
        pretty_table.render_pretty_table(table, title="My Reviews")
        return True

        # this not works? WHY? doshte? 
    #     try : 
    #         render_pretty_table(table, title="My Reviews")
    #     except Exception as e : 
    #         print(Fore.RED + f"Error beautifying reviews: {e}" + Style.RESET_ALL)
    #         return None
    #     return True

    #     except Exception as e:
    #     print(Fore.RED + f"Error fetching reviews: {e}" + Style.RESET_ALL)
    #     return None

    except Exception as e:
        print(Fore.RED + f"Error fetching reviews: {e}" + Style.RESET_ALL)
        return None

