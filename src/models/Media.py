from sqlalchemy import Column, Enum, Integer, String, Text
from sqlalchemy.orm import relationship
import enum
from src.lib.database import Base 


class MediaTypes(enum.Enum):
    MOVIE = "movie"
    TVSHOW = "tvshow"
    MUSIC = "music"

class Media(Base):
    __tablename__ = 'media'
    
    media_id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    media_type = Column(Enum(MediaTypes), nullable=False)
    genre = Column(Text)
    creator = Column(String(255))
    fav = Column(Integer, default=0) # all the users are here # for notifications
    
    # Relationships
    reviews = relationship('Review', back_populates='media_rel') 
    favorites = relationship('Favorite', back_populates='media')
