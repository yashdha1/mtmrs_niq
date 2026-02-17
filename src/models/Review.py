from sqlalchemy import Column, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy import DateTime
from datetime import datetime, timezone
from src.lib.database import Base 


class Review(Base):
    __tablename__ = 'reviews'
    
    reviewid = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.u_id'), nullable=False)
    media_id = Column(Integer, ForeignKey('media.media_id'), nullable=False)
    rating = Column(Integer, nullable=False)
    description = Column(Text) 
    genre = Column(Text)
    
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    # Relationships
    user = relationship('User', foreign_keys=[user_id], back_populates='reviews') 
    media_rel = relationship('Media', back_populates='reviews') 