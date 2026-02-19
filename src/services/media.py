from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Media import Media
from colorama import Fore, Style
from src.lib.pretty_table import render_pretty_table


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


def add_media_review(m_id, rating, description):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        return None
    db = SessionLocal()
    try:
        from src.models.Review import Review

        review = Review(
            user_id=data.get("user_id"),
            media_id=m_id,
            rating=rating,
            description=description,
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        print(Fore.GREEN + "Review added successfully." + Style.RESET_ALL)
    except Exception as e:
        print(Fore.RED + f"Error adding media review: {e}" + Style.RESET_ALL)
    finally:
        db.close()
        return True


def add_bulk_reviews(file_path):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        return None

    import csv

    db = SessionLocal()
    usrid = data.get("user_id")

    try:
        from src.models.Review import Review

        with open(file_path, "r") as file:
            reader = csv.reader(file)
            reviews = []  # store for all the objects
            cnt = 0
            for row in reader:
                cnt += 1
                review = Review(
                    user_id=usrid, media_id=row[0], rating=row[1], description=row[2]
                )
                reviews.append(review)

            db.bulk_save_objects(reviews)
            db.commit()
            print(
                Fore.GREEN
                + f"Reviews added successfully. {cnt} reviews added."
                + Style.RESET_ALL
            )
            return True
    except Exception as e:
        print(Fore.RED + f"Error adding bulk reviews: {e}" + Style.RESET_ALL)
        return None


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
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if data is None:
        print("Invalid session ")
        return None
    db = SessionLocal()
    t = t.upper()
    try:
        media = (
            db.query(Media)
            .filter(Media.media_type == t, Media.genre == genre)
            .order_by(Media.rating.desc())
            .limit(limit)
            .all()
        )
        if not media:
            print(Fore.YELLOW + "No media found." + Style.RESET_ALL)
            return None
        print(f"Now displaying the top rated {type} media in the {genre} genre.")
        render_pretty_table(media, title="Top Rated Media")
        return True
    except Exception as e:
        print(Fore.RED + f"Error getting top rated media: {e}" + Style.RESET_ALL)
        return None