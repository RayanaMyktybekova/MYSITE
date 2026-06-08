from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime,
    Float, ForeignKey, Enum
)
from sqlalchemy.orm import relationship
from mysite.database.db import Base



class UserRole(str, PyEnum):
    HELPER = "helper"
    VOLUNTEER = "volunteer"
    ORGANIZATION = "organization"
    NEEDY = "needy"


class RequestCategory(str, PyEnum):
    FOOD = "food"
    MEDICINE = "medicine"
    CLOTHING = "clothing"
    EDUCATION = "education"
    LEGAL = "legal"
    TRANSPORT = "transport"
    OTHER = "other"


class RequestStatus(str, PyEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class UrgencyLevel(str, PyEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IssueCategory(str, PyEnum):
    TRASH = "trash"
    ROAD = "road"
    LIGHT = "light"
    ECOLOGY = "ecology"
    OTHER = "other"



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.NEEDY, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    avatar = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    location = Column(String(150), nullable=True)
    bio = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    help_requests = relationship("HelpRequest", foreign_keys="HelpRequest.author_id", back_populates="author",cascade="all, delete")
    donations = relationship("Donation", back_populates="donor", cascade="all, delete")
    skills = relationship("SkillExchange", back_populates="author", cascade="all, delete")
    issues = relationship("MapIssue", back_populates="reporter", cascade="all, delete")
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    volunteered_requests = relationship("HelpRequest", foreign_keys="HelpRequest.volunteer_id", back_populates="volunteer")


class HelpRequest(Base):
    __tablename__ = "help_requests"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(Enum(RequestCategory), nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.OPEN)
    urgency = Column(Enum(UrgencyLevel), default=UrgencyLevel.MEDIUM)
    location = Column(String(200), nullable=True)
    image = Column(String(255), nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    volunteer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    author = relationship("User", foreign_keys=[author_id], back_populates="help_requests")
    volunteer = relationship("User", foreign_keys=[volunteer_id], back_populates="volunteered_requests")


class Donation(Base):
    __tablename__ = "donations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)
    image = Column(String(255), nullable=True)
    is_available = Column(Boolean, default=True)
    location = Column(String(200), nullable=True)
    donor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    donor = relationship("User", back_populates="donations")


class SkillExchange(Base):
    __tablename__ = "skill_exchanges"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    offer = Column(Text, nullable=False)       # Мен эмне берем
    request = Column(Text, nullable=False)     # Мен эмне сурайм
    is_free = Column(Boolean, default=False)   # Акысыз сабакпы?
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    author = relationship("User", back_populates="skills")


class MapIssue(Base):
    __tablename__ = "map_issues"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(Enum(IssueCategory), default=IssueCategory.OTHER)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    image = Column(String(255), nullable=True)
    is_resolved = Column(Boolean, default=False)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    reporter = relationship("User", back_populates="issues")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_messages")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(500), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
