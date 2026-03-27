from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from database.database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger, primary_key=True, index=True) 
    username = Column(String, nullable=True)
    default_source = Column(String, default="all")
    headlines_count = Column(Integer, default=5)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    subscriptions = relationship("Subscription", back_populates="user")
    
class NewsSource(Base):
    __tablename__ = "news_sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    url = Column(String)

class Headline(Base):
    __tablename__ = "headlines"
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, index=True)
    title = Column(String)
    link = Column(String, unique=True)
    published_at = Column(DateTime, default=datetime.datetime.utcnow)

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    source = Column(String)
    is_active = Column(Boolean, default=True)
    
    user = relationship("User", back_populates="subscriptions")
