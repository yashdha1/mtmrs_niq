from enum import Enum
from abc import ABC, abstractmethod 


class MediaType(Enum):
    MOVIE = "movie"
    WEB_SHOW = "tvshow"
    MUSIC = "music"

# Absract Product 
class Media(ABC) : 
    @abstractmethod 
    def validate(self) -> bool : 
        """Validate the structure for the Media class."""
        pass

# Concrete Products (defaults allow factory to create with no args)
class Movie(Media):
    def __init__(self, media_id=0, title="", genre="", creator=""):
        self.media_id = media_id
        self.title = title
        self.creator = creator
        self.genre = genre
        self.type = MediaType.MOVIE

    def validate(self) -> bool:
        return bool(self.media_id and self.title and self.creator and self.genre and self.type)


class TVshow(Media):
    def __init__(self, media_id=0, title="", genre="", creator=""):
        self.media_id = media_id
        self.title = title
        self.creator = creator
        self.genre = genre
        self.type = MediaType.WEB_SHOW

    def validate(self) -> bool:
        return bool(self.media_id and self.title and self.creator and self.genre and self.type)


class Music(Media):
    def __init__(self, media_id=0, title="", genre="", creator=""):
        self.media_id = media_id
        self.title = title
        self.creator = creator
        self.genre = genre
        self.type = MediaType.MUSIC

    def validate(self) -> bool:
        return bool(self.media_id and self.title and self.creator and self.genre and self.type) 


# abstract creator factory : 
class MediaFactory(ABC) : 
    @abstractmethod
    def create_media(self, media_id=0, title="", genre="", creator="") -> Media : 
        """Factory method to create media objects based on the media type."""
        pass


# concreate creators : 
class MovieProcessor(MediaFactory):
    def create_media(self, media_id=0, title="", genre="", creator="") -> Media:
        return Movie(media_id=media_id, title=title, genre=genre, creator=creator)

class TVshowProcessor(MediaFactory):
    def create_media(self, media_id=0, title="", genre="", creator="") -> Media:
        return TVshow(media_id=media_id, title=title, genre=genre, creator=creator)

class MusicProcessor(MediaFactory):
    def create_media(self, media_id=0, title="", genre="", creator="") -> Media:
        return Music(media_id=media_id, title=title, genre=genre, creator=creator)


def get_media_product(media_type, media_id=0, title="", genre="", creator=""):
    """Return a concrete Media instance for the given type. Use for validation or type-specific logic."""
    _factories = {
        MediaType.MOVIE: MovieProcessor(),
        MediaType.WEB_SHOW: TVshowProcessor(),
        MediaType.MUSIC: MusicProcessor(),
    }
    # Support model MediaTypes (MOVIE, TVSHOW, MUSIC) by normalizing to MediaType
    if hasattr(media_type, "value"):
        media_type = media_type.value
    if isinstance(media_type, str):
        key = media_type.upper()
        type_map = {"MOVIE": MediaType.MOVIE, "TVSHOW": MediaType.WEB_SHOW, "MUSIC": MediaType.MUSIC}
        media_type = type_map.get(key)
        if media_type is None:
            raise ValueError(f"Unknown media type: {key}")
    factory = _factories.get(media_type)
    if factory is None:
        raise ValueError(f"Unknown media type: {media_type}")
    return factory.create_media(media_id=media_id, title=title, genre=genre, creator=creator)