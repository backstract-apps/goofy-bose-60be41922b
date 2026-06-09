from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Admins(BaseModel):
    name: str
    email: str
    administration_id: str
    security_key_hash: str
    role: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAdmins(BaseModel):
    name: str
    email: str
    administration_id: str
    security_key_hash: str
    role: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AiResponses(BaseModel):
    question: str
    answer: str
    category: Optional[str]=None
    created_by: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAiResponses(BaseModel):
    question: str
    answer: str
    category: Optional[str]=None
    created_by: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BmiRecords(BaseModel):
    user_id: int
    height: float
    height_unit: str
    weight: float
    weight_unit: str
    age: int
    gender: str
    bmi_value: float
    bmi_category: str
    created_at_dt: Optional[Any]=None


class ReadBmiRecords(BaseModel):
    user_id: int
    height: float
    height_unit: str
    weight: float
    weight_unit: str
    age: int
    gender: str
    bmi_value: float
    bmi_category: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyMotivations(BaseModel):
    quote_text: str
    author_name: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDailyMotivations(BaseModel):
    quote_text: str
    author_name: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FitnessContent(BaseModel):
    content_type: str
    name: Optional[str]=None
    description: Optional[str]=None
    bmi_category: str
    duration: Optional[str]=None
    benefits: Optional[str]=None
    image: Optional[str]=None
    sets: Optional[Union[int, float]]=None
    reps: Optional[Union[int, float]]=None
    breakfast: Optional[str]=None
    lunch: Optional[str]=None
    dinner: Optional[str]=None
    protein: Optional[str]=None
    beverages: Optional[str]=None
    water_intake: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFitnessContent(BaseModel):
    content_type: str
    name: Optional[str]=None
    description: Optional[str]=None
    bmi_category: str
    duration: Optional[str]=None
    benefits: Optional[str]=None
    image: Optional[str]=None
    sets: Optional[Union[int, float]]=None
    reps: Optional[Union[int, float]]=None
    breakfast: Optional[str]=None
    lunch: Optional[str]=None
    dinner: Optional[str]=None
    protein: Optional[str]=None
    beverages: Optional[str]=None
    water_intake: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    full_name: str
    username: str
    gender: Optional[str]=None
    dob: Optional[str]=None
    mobile: Optional[str]=None
    bio: Optional[str]=None
    profile_image: Optional[str]=None
    avatar: Optional[str]=None
    join_date: Optional[str]=None
    last_login_dt: Optional[Any]=None
    status: Optional[str]=None
    bmi_category: Optional[str]=None
    theme_preference: Optional[str]=None
    remember_me_token: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    full_name: str
    username: str
    gender: Optional[str]=None
    dob: Optional[str]=None
    mobile: Optional[str]=None
    bio: Optional[str]=None
    profile_image: Optional[str]=None
    avatar: Optional[str]=None
    join_date: Optional[str]=None
    last_login_dt: Optional[Any]=None
    status: Optional[str]=None
    bmi_category: Optional[str]=None
    theme_preference: Optional[str]=None
    remember_me_token: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserActivityLogs(BaseModel):
    user_id: int
    activity_type: str
    activity_detail: Optional[str]=None
    logged_at_dt: Optional[Any]=None


class ReadUserActivityLogs(BaseModel):
    user_id: int
    activity_type: str
    activity_detail: Optional[str]=None
    logged_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAdmins(BaseModel):
    name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    administration_id: str = Field(..., max_length=100)
    security_key_hash: str = Field(..., max_length=255)
    role: Optional[str]=None
    is_active: Optional[int]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDailyMotivations(BaseModel):
    quote_text: str = Field(..., max_length=100)
    author_name: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyMotivationsId(BaseModel):
    id: str = Field(..., max_length=100)
    quote_text: str = Field(..., max_length=100)
    author_name: Optional[str]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBmiRecords(BaseModel):
    user_id: int = Field(...)
    height: Any = Field(...)
    height_unit: str = Field(..., max_length=10)
    weight: Any = Field(...)
    weight_unit: str = Field(..., max_length=10)
    age: int = Field(...)
    gender: str = Field(..., max_length=20)
    bmi_value: Any = Field(...)
    bmi_category: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBmiRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    height: Any = Field(...)
    height_unit: str = Field(..., max_length=10)
    weight: Any = Field(...)
    weight_unit: str = Field(..., max_length=10)
    age: int = Field(...)
    gender: str = Field(..., max_length=20)
    bmi_value: Any = Field(...)
    bmi_category: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiResponses(BaseModel):
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    category: Optional[str]=None
    created_by: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiResponsesId(BaseModel):
    id: str = Field(..., max_length=100)
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    category: Optional[str]=None
    created_by: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFitnessContent(BaseModel):
    content_type: str = Field(..., max_length=20)
    name: Optional[str]=None
    description: Optional[str]=None
    bmi_category: str = Field(..., max_length=30)
    duration: Optional[str]=None
    benefits: Optional[str]=None
    image: Optional[str]=None
    sets: Optional[Union[int, float]]=None
    reps: Optional[Union[int, float]]=None
    breakfast: Optional[str]=None
    lunch: Optional[str]=None
    dinner: Optional[str]=None
    protein: Optional[str]=None
    beverages: Optional[str]=None
    water_intake: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFitnessContentId(BaseModel):
    id: str = Field(..., max_length=100)
    content_type: str = Field(..., max_length=20)
    name: Optional[str]=None
    description: Optional[str]=None
    bmi_category: str = Field(..., max_length=30)
    duration: Optional[str]=None
    benefits: Optional[str]=None
    image: Optional[str]=None
    sets: Optional[Union[int, float]]=None
    reps: Optional[Union[int, float]]=None
    breakfast: Optional[str]=None
    lunch: Optional[str]=None
    dinner: Optional[str]=None
    protein: Optional[str]=None
    beverages: Optional[str]=None
    water_intake: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserActivityLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    activity_type: str = Field(..., max_length=50)
    activity_detail: Optional[str]=None
    logged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserActivityLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    activity_type: str = Field(..., max_length=50)
    activity_detail: Optional[str]=None
    logged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    administration_id: str = Field(..., max_length=100)
    security_key_hash: str = Field(..., max_length=255)
    role: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    username: str = Field(..., max_length=50)
    gender: Optional[str]=None
    dob: Optional[str]=None
    mobile: Optional[str]=None
    bio: Optional[str]=None
    profile_image: Optional[str]=None
    avatar: Optional[str]=None
    join_date: Optional[str]=None
    last_login_dt: Optional[str]=None
    status: Optional[str]=None
    bmi_category: Optional[str]=None
    theme_preference: Optional[str]=None
    remember_me_token: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    username: str = Field(..., max_length=50)
    gender: Optional[str]=None
    dob: Optional[str]=None
    mobile: Optional[str]=None
    bio: Optional[str]=None
    profile_image: Optional[str]=None
    avatar: Optional[str]=None
    join_date: Optional[str]=None
    last_login_dt: Optional[str]=None
    status: Optional[str]=None
    bmi_category: Optional[str]=None
    theme_preference: Optional[str]=None
    remember_me_token: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAdminsIdQueryParams(BaseModel):
    """Query parameter validation for get_admins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyMotivationsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_motivations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyMotivationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_motivations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBmiRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_bmi_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBmiRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bmi_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiResponsesIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiResponsesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFitnessContentIdQueryParams(BaseModel):
    """Query parameter validation for get_fitness_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFitnessContentIdQueryParams(BaseModel):
    """Query parameter validation for delete_fitness_content_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
