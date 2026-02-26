import os
import random
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

from src.lib.logger import log_info, log_error

Base = declarative_base()

DATABASE_URL = os.getenv("SQLITE_URL", "sqlite:///media_reviews.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """Enable foreign keys in SQLite, else it will add without checking the foreign key constraints."""
    if "sqlite" in DATABASE_URL:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def init_db():
    from src.models.Media import Media
    from src.models.Review import Review
    from src.models.User import User
    from src.models.Favorite import Favorite
    Base.metadata.create_all(bind=engine)
    log_info("database", "init_db", "Tables created")

# integrating factory pattern for the object creation, type checking just that
def fill_media_db():
    from src.models.Media import Media, MediaTypes
    from src.parent.MediaFactory import Movie, TVshow, Music
    from faker import Faker

    faker = Faker()
    media_objects: list[Media] = []

    movie_genres = ["Action", "Comedy", "Drama", "Sci-Fi", "Horror", "Romance", "Thriller"]
    tv_genres = ["Drama", "Comedy", "Fantasy", "Crime", "Documentary"]
    music_genres = ["Rock", "Pop", "Jazz", "Hip-Hop", "Electronic", "Classical"]

    # validation for media type -> makes no sense 
    def validate_media(title: str, genre: str, creator: str, media_type: MediaTypes) -> bool:
        temp_id = 1
        if media_type == MediaTypes.MOVIE:
            product = Movie(media_id=temp_id, title=title, genre=genre, creator=creator)
        elif media_type == MediaTypes.TVSHOW:
            product = TVshow(media_id=temp_id, title=title, genre=genre, creator=creator)
        else:
            product = Music(media_id=temp_id, title=title, genre=genre, creator=creator)
        return product.validate()

    session = SessionLocal()
    try:
        if session.query(Media).first() is not None:
            log_info("database", "fill_media_db", "Media table already populated, skipping")
            return
        print("Adding random data")
        for _ in range(1000):
            media_type = random.choice([MediaTypes.MOVIE, MediaTypes.TVSHOW, MediaTypes.MUSIC])
            rate = (random.randint(40, 100)) / 10
            title: str
            genre: str
            creator: str

            if media_type == MediaTypes.MOVIE:
                title = faker.catch_phrase()
                genre = random.choice(movie_genres).upper()
                creator = faker.name()
            elif media_type == MediaTypes.TVSHOW:
                title = faker.bs().title()
                genre = random.choice(tv_genres)
                creator = faker.name()
            else:
                title = faker.word().title() + " " + faker.word().title()
                genre = random.choice(music_genres)
                creator = faker.name()

            # check before inputing: 
            if not validate_media(title, genre, creator, media_type):
                continue

            media_objects.append(
                Media(
                    title=title,
                    media_type=media_type,
                    genre=genre,
                    creator=creator,
                    rating=rate,
                )
            )
        session.bulk_save_objects(media_objects)
        session.commit()
        log_info("database", "fill_media_db", f"Added {len(media_objects)} media entries")

    except Exception as e:
        session.rollback()
        log_error("database", "fill_media_db", f"Error filling media db: {e}", exc_info=True)
        raise
    finally:
        session.close()