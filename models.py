from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class IslamicEvents(Base):
    __tablename__ = "islamic_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title_en = Column(String)
    title_ar = Column(String, nullable=True)
    hijri_month = Column(Integer, nullable=True)
    hijri_day = Column(Integer, nullable=True)
    gregorian_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    significance_content = Column(String, nullable=True)
    category = Column(String, nullable=True)
    recommended_acts = Column(String, nullable=True)
    hadith_references = Column(String, nullable=True)
    is_recurring_annually = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserNotes(Base):
    __tablename__ = "user_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String, nullable=True)
    body = Column(String, nullable=True)
    attached_gregorian_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    attached_hijri_date_str = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    priority = Column(String, nullable=True)
    quran_verse_ref = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    preferred_theme = Column(String, nullable=True)
    primary_calendar = Column(String, nullable=True)
    language = Column(String, nullable=True)
    moon_sighting_method = Column(String, nullable=True)
    notification_preferences = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserReminders(Base):
    __tablename__ = "user_reminders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer)
    trigger_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    recurrence_type = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    alarm_tone = Column(String, nullable=True)
    snooze_count = Column(Integer, nullable=True)
    last_triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


