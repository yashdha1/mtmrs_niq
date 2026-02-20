from src.lib import pretty_table
from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Review import Review
from sqlalchemy.orm import joinedload
from colorama import Fore, Style
 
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
        pretty_table.render_pretty_table(table_data, title="My Reviews")
        return True

    except Exception as e:
        print(Fore.RED + f"Error fetching reviews: {e}" + Style.RESET_ALL)
        return None

def fetch_review_byid(lis):
    db = SessionLocal()
    try:
        table_data = []
        for id in lis:
            review = (
                db.query(Review)
                .options(joinedload(Review.media_rel))
                .filter(Review.reviewid == id)
                .first()
            )
            if not review:
                print(Fore.YELLOW + f"No review found for id {id}." + Style.RESET_ALL)
                continue
            media = review.media_rel
            table_data.append({
                "Review ID": review.reviewid,
                "Rating": review.rating,
                "Description": review.description or "",
                "Genre": review.genre or "",
                "Created At": review.created_at.strftime("%Y-%m-%d"),
                "Media": media.title if media else "N/A",
            })
        if not table_data:
            return None
        pretty_table.render_pretty_table(table_data, title="Review(s) by ID")
        return True
    except Exception as e:
        print(Fore.RED + f"Error fetching review: {e}" + Style.RESET_ALL)
        return None
