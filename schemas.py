from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class IslamicEvents(BaseModel):
    title_en: str
    title_ar: Optional[str]=None
    hijri_month: Optional[Union[int, float]]=None
    hijri_day: Optional[Union[int, float]]=None
    gregorian_date_dt: Optional[Any]=None
    significance_content: Optional[str]=None
    category: Optional[str]=None
    recommended_acts: Optional[str]=None
    hadith_references: Optional[str]=None
    is_recurring_annually: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadIslamicEvents(BaseModel):
    title_en: str
    title_ar: Optional[str]=None
    hijri_month: Optional[Union[int, float]]=None
    hijri_day: Optional[Union[int, float]]=None
    gregorian_date_dt: Optional[Any]=None
    significance_content: Optional[str]=None
    category: Optional[str]=None
    recommended_acts: Optional[str]=None
    hadith_references: Optional[str]=None
    is_recurring_annually: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserNotes(BaseModel):
    user_id: int
    title: Optional[str]=None
    body: Optional[str]=None
    attached_gregorian_date_dt: Optional[Any]=None
    attached_hijri_date_str: Optional[str]=None
    tags: Optional[str]=None
    priority: Optional[str]=None
    quran_verse_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserNotes(BaseModel):
    user_id: int
    title: Optional[str]=None
    body: Optional[str]=None
    attached_gregorian_date_dt: Optional[Any]=None
    attached_hijri_date_str: Optional[str]=None
    tags: Optional[str]=None
    priority: Optional[str]=None
    quran_verse_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    preferred_theme: Optional[str]=None
    primary_calendar: Optional[str]=None
    language: Optional[str]=None
    moon_sighting_method: Optional[str]=None
    notification_preferences: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    preferred_theme: Optional[str]=None
    primary_calendar: Optional[str]=None
    language: Optional[str]=None
    moon_sighting_method: Optional[str]=None
    notification_preferences: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserReminders(BaseModel):
    note_id: int
    trigger_at_dt: Optional[Any]=None
    recurrence_type: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    alarm_tone: Optional[str]=None
    snooze_count: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserReminders(BaseModel):
    note_id: int
    trigger_at_dt: Optional[Any]=None
    recurrence_type: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    alarm_tone: Optional[str]=None
    snooze_count: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    preferred_theme: Optional[str]=None
    primary_calendar: Optional[str]=None
    language: Optional[str]=None
    moon_sighting_method: Optional[str]=None
    notification_preferences: Optional[str]=None
    timezone: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    preferred_theme: Optional[str]=None
    primary_calendar: Optional[str]=None
    language: Optional[str]=None
    moon_sighting_method: Optional[str]=None
    notification_preferences: Optional[str]=None
    timezone: Optional[str]=None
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



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostIslamicEvents(BaseModel):
    title_en: str = Field(..., max_length=255)
    title_ar: Optional[str]=None
    hijri_month: Optional[int]=None
    hijri_day: Optional[int]=None
    gregorian_date_dt: Optional[str]=None
    significance_content: Optional[str]=None
    category: Optional[str]=None
    recommended_acts: Optional[str]=None
    hadith_references: Optional[str]=None
    is_recurring_annually: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutIslamicEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    title_en: str = Field(..., max_length=255)
    title_ar: Optional[str]=None
    hijri_month: Optional[int]=None
    hijri_day: Optional[int]=None
    gregorian_date_dt: Optional[str]=None
    significance_content: Optional[str]=None
    category: Optional[str]=None
    recommended_acts: Optional[str]=None
    hadith_references: Optional[str]=None
    is_recurring_annually: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserNotes(BaseModel):
    user_id: int = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    attached_gregorian_date_dt: Optional[str]=None
    attached_hijri_date_str: Optional[str]=None
    tags: Optional[str]=None
    priority: Optional[str]=None
    quran_verse_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    attached_gregorian_date_dt: Optional[str]=None
    attached_hijri_date_str: Optional[str]=None
    tags: Optional[str]=None
    priority: Optional[str]=None
    quran_verse_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserReminders(BaseModel):
    note_id: Union[int, float] = Field(...)
    trigger_at_dt: Optional[str]=None
    recurrence_type: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    alarm_tone: Optional[str]=None
    snooze_count: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserRemindersId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Union[int, float] = Field(...)
    trigger_at_dt: Optional[str]=None
    recurrence_type: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    alarm_tone: Optional[str]=None
    snooze_count: Optional[Union[int, float]]=None
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserRemindersIdQueryParams(BaseModel):
    """Query parameter validation for get_user_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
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


class GetIslamicEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_islamic_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIslamicEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_islamic_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserRemindersIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_reminders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
