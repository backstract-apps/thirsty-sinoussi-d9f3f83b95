from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_islamic_events(
    request: Request,
    db: Session,
):

    query = db.query(models.IslamicEvents)

    islamic_events_all = query.all()
    islamic_events_all = (
        [new_data.to_dict() for new_data in islamic_events_all]
        if islamic_events_all
        else islamic_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_events_all": islamic_events_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_reminders(
    request: Request,
    db: Session,
):

    query = db.query(models.UserReminders)

    user_reminders_all = query.all()
    user_reminders_all = (
        [new_data.to_dict() for new_data in user_reminders_all]
        if user_reminders_all
        else user_reminders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_reminders_all": user_reminders_all},
    }
    return res


async def get_user_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserReminders)
    query = query.filter(and_(models.UserReminders.id == id))

    user_reminders_one = query.first()

    user_reminders_one = (
        (
            user_reminders_one.to_dict()
            if hasattr(user_reminders_one, "to_dict")
            else vars(user_reminders_one)
        )
        if user_reminders_one
        else user_reminders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_reminders_one": user_reminders_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYWluYm93dmlzaW9uMzFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNDQ3ZGIzZmY2Yjk4NGNlM2JlY2M1YjRjNzdmMDY0NWIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUmFpbmJvd1Zpc2lvbiIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzMxNjY1NCwgImV4cGlyeV90aW1lIjogMTc4MzMxNjY1NH0BdHmW_Bjz6uAn-JdnPI9kcbxXxB59eC8rmS8eq9K1cE442Nghl5vVFQTSYXSL2166TPyn4yiNuGteXTNbUCYH",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b93e354787ea4eb590328b2d7d62efbb",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_user_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.UserNotes)

    user_notes_all = query.all()
    user_notes_all = (
        [new_data.to_dict() for new_data in user_notes_all]
        if user_notes_all
        else user_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notes_all": user_notes_all},
    }
    return res


async def get_user_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotes)
    query = query.filter(and_(models.UserNotes.id == id))

    user_notes_one = query.first()

    user_notes_one = (
        (
            user_notes_one.to_dict()
            if hasattr(user_notes_one, "to_dict")
            else vars(user_notes_one)
        )
        if user_notes_one
        else user_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notes_one": user_notes_one},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    preferred_theme: str = raw_data.preferred_theme
    primary_calendar: str = raw_data.primary_calendar
    language: str = raw_data.language
    moon_sighting_method: str = raw_data.moon_sighting_method
    notification_preferences: str = raw_data.notification_preferences
    timezone: str = raw_data.timezone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "language": language,
        "timezone": timezone,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "preferred_theme": preferred_theme,
        "primary_calendar": primary_calendar,
        "moon_sighting_method": moon_sighting_method,
        "notification_preferences": notification_preferences,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    preferred_theme: str = raw_data.preferred_theme
    primary_calendar: str = raw_data.primary_calendar
    language: str = raw_data.language
    moon_sighting_method: str = raw_data.moon_sighting_method
    notification_preferences: str = raw_data.notification_preferences
    timezone: str = raw_data.timezone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "language": language,
            "timezone": timezone,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "preferred_theme": preferred_theme,
            "primary_calendar": primary_calendar,
            "moon_sighting_method": moon_sighting_method,
            "notification_preferences": notification_preferences,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """zAyEUJMKrrcizgpAUmyfNLzt6zd_aKglOQbuwSq1bdY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """zAyEUJMKrrcizgpAUmyfNLzt6zd_aKglOQbuwSq1bdY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_islamic_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IslamicEvents)
    query = query.filter(and_(models.IslamicEvents.id == id))

    islamic_events_one = query.first()

    islamic_events_one = (
        (
            islamic_events_one.to_dict()
            if hasattr(islamic_events_one, "to_dict")
            else vars(islamic_events_one)
        )
        if islamic_events_one
        else islamic_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_events_one": islamic_events_one},
    }
    return res


async def post_islamic_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostIslamicEvents,
):
    title_en: str = raw_data.title_en
    title_ar: str = raw_data.title_ar
    hijri_month: Union[int, float] = raw_data.hijri_month
    hijri_day: Union[int, float] = raw_data.hijri_day
    gregorian_date_dt: str = convert_to_datetime(raw_data.gregorian_date_dt)
    significance_content: str = raw_data.significance_content
    category: str = raw_data.category
    recommended_acts: str = raw_data.recommended_acts
    hadith_references: str = raw_data.hadith_references
    is_recurring_annually: Union[int, float] = raw_data.is_recurring_annually
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "category": category,
        "title_ar": title_ar,
        "title_en": title_en,
        "hijri_day": hijri_day,
        "hijri_month": hijri_month,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "recommended_acts": recommended_acts,
        "gregorian_date_dt": gregorian_date_dt,
        "hadith_references": hadith_references,
        "significance_content": significance_content,
        "is_recurring_annually": is_recurring_annually,
    }
    new_islamic_events = models.IslamicEvents(**record_to_be_added)
    db.add(new_islamic_events)
    db.commit()
    db.refresh(new_islamic_events)
    islamic_events_inserted_record = new_islamic_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_events_inserted_record": islamic_events_inserted_record},
    }
    return res


async def put_islamic_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIslamicEventsId,
):
    id: str = raw_data.id
    title_en: str = raw_data.title_en
    title_ar: str = raw_data.title_ar
    hijri_month: Union[int, float] = raw_data.hijri_month
    hijri_day: Union[int, float] = raw_data.hijri_day
    gregorian_date_dt: str = convert_to_datetime(raw_data.gregorian_date_dt)
    significance_content: str = raw_data.significance_content
    category: str = raw_data.category
    recommended_acts: str = raw_data.recommended_acts
    hadith_references: str = raw_data.hadith_references
    is_recurring_annually: Union[int, float] = raw_data.is_recurring_annually
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.IslamicEvents)
    query = query.filter(and_(models.IslamicEvents.id == id))
    islamic_events_edited_record = query.first()

    if islamic_events_edited_record:
        for key, value in {
            "id": id,
            "category": category,
            "title_ar": title_ar,
            "title_en": title_en,
            "hijri_day": hijri_day,
            "hijri_month": hijri_month,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "recommended_acts": recommended_acts,
            "gregorian_date_dt": gregorian_date_dt,
            "hadith_references": hadith_references,
            "significance_content": significance_content,
            "is_recurring_annually": is_recurring_annually,
        }.items():
            setattr(islamic_events_edited_record, key, value)

        db.commit()

        db.refresh(islamic_events_edited_record)

        islamic_events_edited_record = (
            islamic_events_edited_record.to_dict()
            if hasattr(islamic_events_edited_record, "to_dict")
            else vars(islamic_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_events_edited_record": islamic_events_edited_record},
    }
    return res


async def delete_islamic_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.IslamicEvents)
    query = query.filter(and_(models.IslamicEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        islamic_events_deleted = record_to_delete.to_dict()
    else:
        islamic_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"islamic_events_deleted": islamic_events_deleted},
    }
    return res


async def post_user_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    attached_gregorian_date_dt: str = convert_to_datetime(
        raw_data.attached_gregorian_date_dt
    )
    attached_hijri_date_str: str = raw_data.attached_hijri_date_str
    tags: str = raw_data.tags
    priority: str = raw_data.priority
    quran_verse_ref: str = raw_data.quran_verse_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "tags": tags,
        "title": title,
        "user_id": user_id,
        "priority": priority,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "quran_verse_ref": quran_verse_ref,
        "attached_hijri_date_str": attached_hijri_date_str,
        "attached_gregorian_date_dt": attached_gregorian_date_dt,
    }
    new_user_notes = models.UserNotes(**record_to_be_added)
    db.add(new_user_notes)
    db.commit()
    db.refresh(new_user_notes)
    user_notes_inserted_record = new_user_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notes_inserted_record": user_notes_inserted_record},
    }
    return res


async def put_user_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    attached_gregorian_date_dt: str = convert_to_datetime(
        raw_data.attached_gregorian_date_dt
    )
    attached_hijri_date_str: str = raw_data.attached_hijri_date_str
    tags: str = raw_data.tags
    priority: str = raw_data.priority
    quran_verse_ref: str = raw_data.quran_verse_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserNotes)
    query = query.filter(and_(models.UserNotes.id == id))
    user_notes_edited_record = query.first()

    if user_notes_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "tags": tags,
            "title": title,
            "user_id": user_id,
            "priority": priority,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "quran_verse_ref": quran_verse_ref,
            "attached_hijri_date_str": attached_hijri_date_str,
            "attached_gregorian_date_dt": attached_gregorian_date_dt,
        }.items():
            setattr(user_notes_edited_record, key, value)

        db.commit()

        db.refresh(user_notes_edited_record)

        user_notes_edited_record = (
            user_notes_edited_record.to_dict()
            if hasattr(user_notes_edited_record, "to_dict")
            else vars(user_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notes_edited_record": user_notes_edited_record},
    }
    return res


async def delete_user_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotes)
    query = query.filter(and_(models.UserNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_notes_deleted = record_to_delete.to_dict()
    else:
        user_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notes_deleted": user_notes_deleted},
    }
    return res


async def post_user_reminders(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserReminders,
):
    note_id: Union[int, float] = raw_data.note_id
    trigger_at_dt: str = convert_to_datetime(raw_data.trigger_at_dt)
    recurrence_type: str = raw_data.recurrence_type
    is_active: Union[int, float] = raw_data.is_active
    alarm_tone: str = raw_data.alarm_tone
    snooze_count: Union[int, float] = raw_data.snooze_count
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "note_id": note_id,
        "is_active": is_active,
        "alarm_tone": alarm_tone,
        "snooze_count": snooze_count,
        "created_at_dt": created_at_dt,
        "trigger_at_dt": trigger_at_dt,
        "updated_at_dt": updated_at_dt,
        "recurrence_type": recurrence_type,
        "last_triggered_at_dt": last_triggered_at_dt,
    }
    new_user_reminders = models.UserReminders(**record_to_be_added)
    db.add(new_user_reminders)
    db.commit()
    db.refresh(new_user_reminders)
    user_reminders_inserted_record = new_user_reminders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_reminders_inserted_record": user_reminders_inserted_record},
    }
    return res


async def put_user_reminders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserRemindersId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    trigger_at_dt: str = convert_to_datetime(raw_data.trigger_at_dt)
    recurrence_type: str = raw_data.recurrence_type
    is_active: Union[int, float] = raw_data.is_active
    alarm_tone: str = raw_data.alarm_tone
    snooze_count: Union[int, float] = raw_data.snooze_count
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserReminders)
    query = query.filter(and_(models.UserReminders.id == id))
    user_reminders_edited_record = query.first()

    if user_reminders_edited_record:
        for key, value in {
            "id": id,
            "note_id": note_id,
            "is_active": is_active,
            "alarm_tone": alarm_tone,
            "snooze_count": snooze_count,
            "created_at_dt": created_at_dt,
            "trigger_at_dt": trigger_at_dt,
            "updated_at_dt": updated_at_dt,
            "recurrence_type": recurrence_type,
            "last_triggered_at_dt": last_triggered_at_dt,
        }.items():
            setattr(user_reminders_edited_record, key, value)

        db.commit()

        db.refresh(user_reminders_edited_record)

        user_reminders_edited_record = (
            user_reminders_edited_record.to_dict()
            if hasattr(user_reminders_edited_record, "to_dict")
            else vars(user_reminders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_reminders_edited_record": user_reminders_edited_record},
    }
    return res


async def delete_user_reminders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserReminders)
    query = query.filter(and_(models.UserReminders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_reminders_deleted = record_to_delete.to_dict()
    else:
        user_reminders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_reminders_deleted": user_reminders_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """zAyEUJMKrrcizgpAUmyfNLzt6zd_aKglOQbuwSq1bdY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
