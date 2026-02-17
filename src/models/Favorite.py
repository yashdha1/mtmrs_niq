from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import relationship
from src.lib.database import Base


class Favorite(Base):
    __tablename__ = 'favorites' 

    user_id = Column(Integer, ForeignKey('users.u_id'), primary_key=True, nullable=False)
    media_id = Column(Integer, ForeignKey('media.media_id'), primary_key=True, nullable=False)

    user = relationship('User', back_populates='favorites')
    media = relationship('Media', back_populates='favorites')