import time
from concurrent.futures import ThreadPoolExecutor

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

# ###########################################
def helper(curr_rating, media_id, db=None):
    """
    Update Media.rating for one new review.
    Formula: new_avg = (old_avg * old_count + new_rating) / (old_count + 1).
    If db is passed, reuse it (caller commits/closes). Otherwise open/close here.
    """
    own_session = db is None
    if own_session:
        db = SessionLocal()
    try:
        curr_rating = float(curr_rating)
        total = db.query(Review).filter(Review.media_id == media_id).count()
        if total == 0:
            new_rating = curr_rating
        else:
            curr_media_rating = (
                db.query(Media.rating).filter(Media.media_id == media_id).scalar()
            )
            new_rating = round(
                (curr_media_rating * total + curr_rating) / (total + 1)
            )
        db.query(Media).filter(Media.media_id == media_id).update(
            {"rating": new_rating}, synchronize_session=False
        )
        if own_session:
            db.commit()
        return new_rating
    except Exception as e:
        if own_session:
            db.rollback()
        print(Fore.RED + f"Error updating rating: {e}" + Style.RESET_ALL)
        return None
    finally:
        if own_session:
            db.close()
# ###########################################

# adding single review
def add_media_review(m_id, rating, description):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        return None
    db = SessionLocal()
    try:
        from src.models.Review import Review

        # prev was too slow : 
        helper(rating, m_id, db=db)
        review = Review(
            user_id=data.get("user_id"),
            media_id=m_id,
            rating=rating,
            description=description,
        )

        # cache for the notification 
        
        db.add(review)
        db.commit()
        db.refresh(review)
        from src.lib.notify import notify_users_review
        notify_users_review(db, m_id, review.reviewid)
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
        with open(file_path, "r") as file:
            rows = list(csv.reader(file))
        if not rows:
            print(Fore.YELLOW + "No rows in file." + Style.RESET_ALL)
            return None
            
        # if rows[0][0].strip().lower() in ("m_id", "media_id", "mid") or not rows[0][0].strip().isdigit():
        #     rows = rows[1:]
        if not rows:
            print(Fore.YELLOW + "No data rows in file." + Style.RESET_ALL)
            return None

        st = time.perf_counter()
        reviews = []
        by_media = {}
        for row in rows:
            try:
                mid, rating = int(row[0]), int(row[1])
            except (ValueError, IndexError):
                continue  # skip bad rows
            desc = row[2] if len(row) > 2 else ""


            # TODO : removing the genre wali field.
            reviews.append(
                Review(user_id=usrid, media_id=mid, rating=rating, description=desc)
            )
            by_media.setdefault(mid, []).append((rating, desc))
        media_ids = list(by_media.keys())
        current_ratings = {
            m.media_id: (m.rating or 0)
            for m in db.query(Media).filter(Media.media_id.in_(media_ids)).all()
        }
        counts = dict(
            db.query(Review.media_id, func.count(Review.reviewid))
            .filter(Review.media_id.in_(media_ids))
            .group_by(Review.media_id)
            .all()
        )
        db.bulk_save_objects(reviews)
        db.flush()
        for mid in media_ids:
            old_rating = current_ratings.get(mid, 0)
            old_count = counts.get(mid, 0)
            new_ratings = [r for r, _ in by_media[mid]]  # already ints
            n = len(new_ratings)
            total_sum = old_rating * old_count + sum(new_ratings)
            new_count = old_count + n
            new_rating = round(total_sum / new_count) if new_count else 0
            db.query(Media).filter(Media.media_id == mid).update(
                {"rating": new_rating}, synchronize_session=False
            )
        db.commit()
        ed = time.perf_counter()
        print(Fore.GREEN + f"Reviews added successfully. {len(reviews)} reviews added." + Style.RESET_ALL)
        print(Fore.CYAN + f"[add_bulk_reviews] st-ed time: {ed - st:.3f}s" + Style.RESET_ALL)
        return True
    except Exception as e:
        db.rollback()
        print(Fore.RED + f"Error adding bulk reviews: {e}" + Style.RESET_ALL)
        return None
    finally:
        db.close()


def _process_chunk(chunk_rows, user_id):
    """
    Process one chunk of bulk reviews in a dedicated DB session (for use in worker threads).
    chunk_rows: list of (mid, rating, desc) tuples.
    """
    if not chunk_rows:
        return
    db = SessionLocal()
    try:
        reviews = []
        by_media = {}
        for mid, rating, desc in chunk_rows:
            reviews.append(
                Review(user_id=user_id, media_id=mid, rating=rating, description=desc)
            )
            by_media.setdefault(mid, []).append((rating, desc))
        media_ids = list(by_media.keys())
        current_ratings = {
            m.media_id: (m.rating or 0)
            for m in db.query(Media).filter(Media.media_id.in_(media_ids)).all()
        }
        counts = dict(
            db.query(Review.media_id, func.count(Review.reviewid))
            .filter(Review.media_id.in_(media_ids))
            .group_by(Review.media_id)
            .all()
        )
        db.bulk_save_objects(reviews)
        db.flush()
        for mid in media_ids:
            old_rating = current_ratings.get(mid, 0)
            old_count = counts.get(mid, 0)
            new_ratings = [r for r, _ in by_media[mid]]
            n = len(new_ratings)
            total_sum = old_rating * old_count + sum(new_ratings)
            new_count = old_count + n
            new_rating = round(total_sum / new_count) if new_count else 0
            db.query(Media).filter(Media.media_id == mid).update(
                {"rating": new_rating}, synchronize_session=False
            )
        db.commit()
    except Exception as e:
        db.rollback()
        raise
    finally:
        db.close()


def add_bulk_reviews_threaded(file_path, num_threads=4):
    """
    Bulk review offloaded to child threads: chunks rows, processes each chunk in a
    worker (same logic as add_bulk_reviews per chunk), then invalidates cache.
    Includes st-ed timer to compare with add_bulk_reviews.
    """
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        return None

    import csv
    from src.lib.cache import delete_pattern

    try:
        with open(file_path, "r") as file:
            raw_rows = list(csv.reader(file))
        if not raw_rows:
            print(Fore.YELLOW + "No rows in file." + Style.RESET_ALL)
            return None

        rows = []
        for row in raw_rows:
            try:
                mid, rating = int(row[0]), int(row[1])
            except (ValueError, IndexError):
                continue
            desc = row[2] if len(row) > 2 else ""
            rows.append((mid, rating, desc))
        if not rows:
            print(Fore.YELLOW + "No data rows in file." + Style.RESET_ALL)
            return None

        num_threads = min(num_threads, len(rows)) or 1
        chunk_size = len(rows) // num_threads
        remainder = len(rows) % num_threads
        chunks = []
        start = 0
        for i in range(num_threads):
            end = start + chunk_size + (1 if i < remainder else 0)
            if start < end:
                chunks.append(rows[start:end])
            start = end

        st = time.perf_counter()
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = []
            for i, chunk in enumerate(chunks, 1):
                futures.append(
                    executor.submit(_process_chunk, chunk, data.get("user_id"))
                )
            for f in futures:
                f.result()

        delete_pattern("recommend:*")
        delete_pattern("media:list:*")

        ed = time.perf_counter()
        print(Fore.GREEN + f"Bulk review done - {len(rows)} reviews processed." + Style.RESET_ALL)
        print(Fore.CYAN + f"[add_bulk_reviews_threaded] st-ed time: {ed - st:.3f}s" + Style.RESET_ALL)
        return True
    except Exception as e:
        print(Fore.RED + f"Error in bulk review (threaded): {e}" + Style.RESET_ALL)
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