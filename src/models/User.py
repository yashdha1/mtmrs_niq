from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy import DateTime
from datetime import datetime, timezone
from lib.database import Base 


class User(Base):
    __tablename__ = "users"

    u_id = Column(Integer, primary_key=True, autoincrement=True)
    password = Column(String(255), nullable=False)
    username = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), nullable=True)
    
    # Relationships
    reviews = relationship('Review', foreign_keys='Review.user_id', back_populates='user')
    sessions = relationship('Session', back_populates='user')
    favorites = relationship('Favorite', back_populates='user')

class Session(Base):
    __tablename__ = 'sessions'
    
    session_id = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.u_id'), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)
    
    # Relationships
    user = relationship('User', back_populates='sessions')