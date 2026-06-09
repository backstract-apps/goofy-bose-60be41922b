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




class Admins(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    email = Column(String)
    administration_id = Column(String)
    security_key_hash = Column(String)
    role = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AiResponses(Base):
    __tablename__ = "ai_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question = Column(String)
    answer = Column(String)
    category = Column(String, nullable=True)
    created_by = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BmiRecords(Base):
    __tablename__ = "bmi_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    height = Column(Float)
    height_unit = Column(String)
    weight = Column(Float)
    weight_unit = Column(String)
    age = Column(Integer)
    gender = Column(String)
    bmi_value = Column(Float)
    bmi_category = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyMotivations(Base):
    __tablename__ = "daily_motivations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quote_text = Column(String)
    author_name = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FitnessContent(Base):
    __tablename__ = "fitness_content"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content_type = Column(String)
    name = Column(String, nullable=True)
    description = Column(String, nullable=True)
    bmi_category = Column(String)
    duration = Column(String, nullable=True)
    benefits = Column(String, nullable=True)
    image = Column(String, nullable=True)
    sets = Column(Integer, nullable=True)
    reps = Column(Integer, nullable=True)
    breakfast = Column(String, nullable=True)
    lunch = Column(String, nullable=True)
    dinner = Column(String, nullable=True)
    protein = Column(String, nullable=True)
    beverages = Column(String, nullable=True)
    water_intake = Column(String, nullable=True)
    calories = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    username = Column(String)
    gender = Column(String, nullable=True)
    dob = Column(String, nullable=True)
    mobile = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    profile_image = Column(String, nullable=True)
    avatar = Column(String, nullable=True)
    join_date = Column(String, nullable=True)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    bmi_category = Column(String, nullable=True)
    theme_preference = Column(String, nullable=True)
    remember_me_token = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserActivityLogs(Base):
    __tablename__ = "user_activity_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    activity_type = Column(String)
    activity_detail = Column(String, nullable=True)
    logged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


