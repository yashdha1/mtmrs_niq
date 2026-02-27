import time
from concurrent.futures import ThreadPoolExecutor

from src.lib import pretty_table
from src.lib.database import SessionLocal
from src.lib.redis_c import validate_session
from src.lib.SessionManager import SessionManager
from src.models.Media import Media
from src.models.Review import Review
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from colorama import Fore, Style
from src.lib.logger import log_user_action, log_info, log_error

def fetch_my_review():
    data = validate_session(SessionManager.get_stored_id(), SessionManager.get_stored_session())
    if not data:
        log_info("reviews", "fetch_my_review", "Invalid or expired session")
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
            log_info("reviews", "fetch_my_review", "No reviews found")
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
        log_info("reviews", "fetch_my_review", "Fetched user reviews")
        return True

    except Exception as e:
        log_error("reviews", "fetch_my_review", f"Error fetching reviews: {e}", exc_info=True)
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
        log_error("reviews", "fetch_review_byid", f"Error fetching review: {e}", exc_info=True)
        print(Fore.RED + f"Error fetching review: {e}" + Style.RESET_ALL)
        return None

# ###########################################
def helper(curr_rating, media_id, db=None):
    """ 
    Formula: new_average = (old_avg * old_count + new_rating) / (old_count + 1). 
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
        log_error("reviews", "helper", f"Error updating rating: {e}", exc_info=True)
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
        log_info("reviews", "add_media_review", "Invalid or expired session")
        return None
    user_id = data.get("user_id")
    db = SessionLocal()
    try:
        media_exist = db.query(Media).filter(Media.media_id == m_id).first()
        if not media_exist : 
            print(Fore.YELLOW + "Media not found!" + Style.RESET_ALL)
            return None
        existing = (
            db.query(Review)
            .filter(Review.user_id == user_id, Review.media_id == m_id)
            .first()
        )
        if existing: # update
            total = db.query(Review).filter(Review.media_id == m_id).count()

            # updating the media rating here itself
            curr_media_rating = (
                db.query(Media.rating).filter(Media.media_id == m_id).scalar()
            )
            new_rating_media = round(
                (curr_media_rating * total - existing.rating + float(rating)) / total, 
                1
            )
            db.query(Media).filter(Media.media_id == m_id).update(
                {"rating": new_rating_media}, synchronize_session=False
            )

            # updating the review.
            existing.rating = rating
            existing.description = description

            # commit
            db.commit()
            db.refresh(existing)

            # notify the users who have this media in their favorites. 
            
            from src.lib.notify import notify_users_review
            notify_users_review(db, m_id, existing.reviewid)

            log_user_action(user_id=user_id, username=data.get("username", ""), action="REVIEW_UPDATED", details=f"media_id={m_id}")
            print(Fore.GREEN + "Review updated successfully." + Style.RESET_ALL)
        else:
            # create new review
            helper(rating, m_id, db=db)
            review = Review(
                user_id=user_id,
                media_id=m_id,
                rating=rating,
                description=description,
            )
            db.add(review)
            db.commit()
            db.refresh(review)
            
            from src.lib.notify import notify_users_review
            notify_users_review(db, m_id, review.reviewid)
            log_user_action(user_id=user_id, username=data.get("username", ""), action="REVIEW_ADDED", details=f"media_id={m_id}")
            print(Fore.GREEN + "Review added successfully." + Style.RESET_ALL)
    except Exception as e:
        log_error("reviews", "add_media_review", f"Error adding media review: {e}", exc_info=True)
        print(Fore.RED + f"Error adding media review: {e}" + Style.RESET_ALL)
    finally:
        db.close()
        return True

def add_bulk_reviews(file_path):
    data = validate_session(
        SessionManager.get_stored_id(), SessionManager.get_stored_session()
    )
    if not data:
        log_info("reviews", "add_bulk_reviews", "Invalid or expired session")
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

        st = time.perf_counter()
        reviews = []
        by_media = {}
        for row in rows:
            try:
                mid, rating = int(row[0]), float(row[1])
            except (ValueError, IndexError):
                continue  # skip bad rows
            desc = row[2] if len(row) > 2 else ""


            # TODO : removing the genre wali field.
            reviews.append(
                Review(user_id=usrid, media_id=mid, rating=rating, description=desc)
            )
            by_media.setdefault(mid, []).append(rating)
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
            new_ratings = by_media[mid]  # already ints
            n = len(new_ratings)
            total_sum = old_rating * old_count + sum(new_ratings)
            new_count = old_count + n
            new_rating = round(total_sum / new_count , 1) if new_count else 0
            db.query(Media).filter(Media.media_id == mid).update(
                {"rating": new_rating}, synchronize_session=False
            )
        db.commit()
        ed = time.perf_counter()
        log_user_action(user_id=usrid, username=data.get("username", ""), action="BULK_REVIEWS", details=f"{len(reviews)} reviews")
        print(Fore.GREEN + f"Reviews added successfully. {len(reviews)} reviews added." + Style.RESET_ALL)
        print(Fore.CYAN + f"[add_bulk_reviews] st-ed time: {ed - st:.3f}s" + Style.RESET_ALL)
        return True
    except Exception as e:
        db.rollback()
        log_error("reviews", "add_bulk_reviews", f"Error adding bulk reviews: {e}", exc_info=True)
        print(Fore.RED + f"Error adding bulk reviews: {e}" + Style.RESET_ALL)
        return None
    finally:
        db.close()

def batch_processor(chunk_rows, user_id):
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
            new_rating = round(total_sum / new_count, 1) if new_count else 0

            # update the rating in the media TABLE : 
            db.query(Media).filter(Media.media_id == mid).update(
                {"rating": new_rating}, synchronize_session=False
            )
        db.commit()
    except Exception as e:
        log_error("reviews", "batch_processor", f"Error processing chunk: {e}", exc_info=True)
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
        log_info("reviews", "add_bulk_reviews_threaded", "Invalid or expired session")
        return None

    import csv 

    try:
        st = time.perf_counter()
        with open(file_path, "r") as file:
            # reading it at once , not ideal
            raw_rows = list(csv.reader(file))
        if not raw_rows:
            print(Fore.YELLOW + "No rows in file." + Style.RESET_ALL)
            return None

        rows = []
        for row in raw_rows:
            try:
                mid, rating = int(row[0]), float(row[1])
            except (ValueError, IndexError):
                continue
            desc = row[2] if len(row) > 2 else ""
            rows.append((mid, rating, desc))
        if not rows:
            print(Fore.YELLOW + "No data rows in file." + Style.RESET_ALL)
            return None

        chunk_size = len(rows) // num_threads
        remainder = len(rows) % num_threads
        chunks = []
        start = 0

        for i in range(num_threads):
            end = start + chunk_size + (1 if i < remainder else 0)
            if start < end:
                chunks.append(rows[start:end])
            start = end

        # executor: 
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = []
            for i, chunk in enumerate(chunks, 1):
                futures.append(
                    executor.submit(batch_processor, chunk, data.get("user_id"))
                )
            for f in futures:
                f.result()
        

        ed = time.perf_counter()
        log_user_action(user_id=data.get("user_id"), username=data.get("username", ""), action="BULK_REVIEWS_THREADED", details=f"{len(rows)} reviews")
        print(Fore.GREEN + f"Bulk review done - {len(rows)} reviews processed." + Style.RESET_ALL)
        print(Fore.CYAN + f"[add_bulk_reviews_threaded] st-ed time: {ed - st:.3f}s" + Style.RESET_ALL)
        return True
    except Exception as e:
        log_error("reviews", "add_bulk_reviews_threaded", f"Error in bulk review (threaded): {e}", exc_info=True)
        print(Fore.RED + f"Error in bulk review (threaded): {e}" + Style.RESET_ALL)
        return None
