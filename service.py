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

    secret_key = """NXT3PZpgH7nMz8wpoHxGUgW_-daywC-9opwHoq_wk7U="""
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


async def get_admins(
    request: Request,
    db: Session,
):

    query = db.query(models.Admins)

    admins_all = query.all()
    admins_all = (
        [new_data.to_dict() for new_data in admins_all] if admins_all else admins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admins_all": admins_all},
    }
    return res


async def get_admins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Admins)
    query = query.filter(and_(models.Admins.id == id))

    admins_one = query.first()

    admins_one = (
        (admins_one.to_dict() if hasattr(admins_one, "to_dict") else vars(admins_one))
        if admins_one
        else admins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admins_one": admins_one},
    }
    return res


async def post_admins(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdmins,
):
    name: str = raw_data.name
    email: str = raw_data.email
    administration_id: str = raw_data.administration_id
    security_key_hash: str = raw_data.security_key_hash
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "role": role,
        "email": email,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "updated_at_dt": updated_at_dt,
        "administration_id": administration_id,
        "security_key_hash": security_key_hash,
    }
    new_admins = models.Admins(**record_to_be_added)
    db.add(new_admins)
    db.commit()
    db.refresh(new_admins)
    admins_inserted_record = new_admins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admins_inserted_record": admins_inserted_record},
    }
    return res


async def get_ai_responses(
    request: Request,
    db: Session,
):

    query = db.query(models.AiResponses)

    ai_responses_all = query.all()
    ai_responses_all = (
        [new_data.to_dict() for new_data in ai_responses_all]
        if ai_responses_all
        else ai_responses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_all": ai_responses_all},
    }
    return res


async def get_daily_motivations(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyMotivations)

    daily_motivations_all = query.all()
    daily_motivations_all = (
        [new_data.to_dict() for new_data in daily_motivations_all]
        if daily_motivations_all
        else daily_motivations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_motivations_all": daily_motivations_all},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkYWtzaGtoZW53YWwxMjNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMTM3N2U5OGU3YTc3NDEyZTgzNmIyMWQ0NmZkZjI0MjEiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiRGFrc2hraGVud2FsIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNDQ0NjMwLCAiZXhwaXJ5X3RpbWUiOiAxNzgxNDQ0NjMwfUD5SpzrkoQh0ngBv0k_DlBElfDW4aJ2JY_4XqfZcrt7D_440rwVrq-ZdDDe_2SJRz8KX9xYw_3uu80z1Y3f0w4",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_bab43e36a83b47f5820281ebbaf855f8",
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


async def get_user_activity_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.UserActivityLogs)

    user_activity_logs_all = query.all()
    user_activity_logs_all = (
        [new_data.to_dict() for new_data in user_activity_logs_all]
        if user_activity_logs_all
        else user_activity_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_logs_all": user_activity_logs_all},
    }
    return res


async def get_bmi_records(
    request: Request,
    db: Session,
):

    query = db.query(models.BmiRecords)

    bmi_records_all = query.all()
    bmi_records_all = (
        [new_data.to_dict() for new_data in bmi_records_all]
        if bmi_records_all
        else bmi_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_all": bmi_records_all},
    }
    return res


async def get_daily_motivations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyMotivations)
    query = query.filter(and_(models.DailyMotivations.id == id))

    daily_motivations_one = query.first()

    daily_motivations_one = (
        (
            daily_motivations_one.to_dict()
            if hasattr(daily_motivations_one, "to_dict")
            else vars(daily_motivations_one)
        )
        if daily_motivations_one
        else daily_motivations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_motivations_one": daily_motivations_one},
    }
    return res


async def post_daily_motivations(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyMotivations,
):
    quote_text: str = raw_data.quote_text
    author_name: str = raw_data.author_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "quote_text": quote_text,
        "author_name": author_name,
        "created_at_dt": created_at_dt,
    }
    new_daily_motivations = models.DailyMotivations(**record_to_be_added)
    db.add(new_daily_motivations)
    db.commit()
    db.refresh(new_daily_motivations)
    daily_motivations_inserted_record = new_daily_motivations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_motivations_inserted_record": daily_motivations_inserted_record
        },
    }
    return res


async def put_daily_motivations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyMotivationsId,
):
    id: str = raw_data.id
    quote_text: str = raw_data.quote_text
    author_name: str = raw_data.author_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyMotivations)
    query = query.filter(and_(models.DailyMotivations.id == id))
    daily_motivations_edited_record = query.first()

    if daily_motivations_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "quote_text": quote_text,
            "author_name": author_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(daily_motivations_edited_record, key, value)

        db.commit()

        db.refresh(daily_motivations_edited_record)

        daily_motivations_edited_record = (
            daily_motivations_edited_record.to_dict()
            if hasattr(daily_motivations_edited_record, "to_dict")
            else vars(daily_motivations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_motivations_edited_record": daily_motivations_edited_record},
    }
    return res


async def delete_daily_motivations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyMotivations)
    query = query.filter(and_(models.DailyMotivations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_motivations_deleted = record_to_delete.to_dict()
    else:
        daily_motivations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_motivations_deleted": daily_motivations_deleted},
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

    secret_key = """NXT3PZpgH7nMz8wpoHxGUgW_-daywC-9opwHoq_wk7U="""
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


async def get_bmi_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))

    bmi_records_one = query.first()

    bmi_records_one = (
        (
            bmi_records_one.to_dict()
            if hasattr(bmi_records_one, "to_dict")
            else vars(bmi_records_one)
        )
        if bmi_records_one
        else bmi_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_one": bmi_records_one},
    }
    return res


async def post_bmi_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostBmiRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    height: float = raw_data.height
    height_unit: str = raw_data.height_unit
    weight: float = raw_data.weight
    weight_unit: str = raw_data.weight_unit
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    bmi_value: float = raw_data.bmi_value
    bmi_category: str = raw_data.bmi_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "age": age,
        "gender": gender,
        "height": height,
        "weight": weight,
        "user_id": user_id,
        "bmi_value": bmi_value,
        "height_unit": height_unit,
        "weight_unit": weight_unit,
        "bmi_category": bmi_category,
        "created_at_dt": created_at_dt,
    }
    new_bmi_records = models.BmiRecords(**record_to_be_added)
    db.add(new_bmi_records)
    db.commit()
    db.refresh(new_bmi_records)
    bmi_records_inserted_record = new_bmi_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_inserted_record": bmi_records_inserted_record},
    }
    return res


async def put_bmi_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBmiRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    height: float = raw_data.height
    height_unit: str = raw_data.height_unit
    weight: float = raw_data.weight
    weight_unit: str = raw_data.weight_unit
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    bmi_value: float = raw_data.bmi_value
    bmi_category: str = raw_data.bmi_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))
    bmi_records_edited_record = query.first()

    if bmi_records_edited_record:
        for key, value in {
            "id": id,
            "age": age,
            "gender": gender,
            "height": height,
            "weight": weight,
            "user_id": user_id,
            "bmi_value": bmi_value,
            "height_unit": height_unit,
            "weight_unit": weight_unit,
            "bmi_category": bmi_category,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bmi_records_edited_record, key, value)

        db.commit()

        db.refresh(bmi_records_edited_record)

        bmi_records_edited_record = (
            bmi_records_edited_record.to_dict()
            if hasattr(bmi_records_edited_record, "to_dict")
            else vars(bmi_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_edited_record": bmi_records_edited_record},
    }
    return res


async def delete_bmi_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BmiRecords)
    query = query.filter(and_(models.BmiRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bmi_records_deleted = record_to_delete.to_dict()
    else:
        bmi_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bmi_records_deleted": bmi_records_deleted},
    }
    return res


async def get_ai_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))

    ai_responses_one = query.first()

    ai_responses_one = (
        (
            ai_responses_one.to_dict()
            if hasattr(ai_responses_one, "to_dict")
            else vars(ai_responses_one)
        )
        if ai_responses_one
        else ai_responses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_one": ai_responses_one},
    }
    return res


async def post_ai_responses(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiResponses,
):
    question: str = raw_data.question
    answer: str = raw_data.answer
    category: str = raw_data.category
    created_by: str = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "answer": answer,
        "category": category,
        "question": question,
        "created_by": created_by,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_ai_responses = models.AiResponses(**record_to_be_added)
    db.add(new_ai_responses)
    db.commit()
    db.refresh(new_ai_responses)
    ai_responses_inserted_record = new_ai_responses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_inserted_record": ai_responses_inserted_record},
    }
    return res


async def put_ai_responses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiResponsesId,
):
    id: str = raw_data.id
    question: str = raw_data.question
    answer: str = raw_data.answer
    category: str = raw_data.category
    created_by: str = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))
    ai_responses_edited_record = query.first()

    if ai_responses_edited_record:
        for key, value in {
            "id": id,
            "answer": answer,
            "category": category,
            "question": question,
            "created_by": created_by,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(ai_responses_edited_record, key, value)

        db.commit()

        db.refresh(ai_responses_edited_record)

        ai_responses_edited_record = (
            ai_responses_edited_record.to_dict()
            if hasattr(ai_responses_edited_record, "to_dict")
            else vars(ai_responses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_edited_record": ai_responses_edited_record},
    }
    return res


async def delete_ai_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiResponses)
    query = query.filter(and_(models.AiResponses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_responses_deleted = record_to_delete.to_dict()
    else:
        ai_responses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_responses_deleted": ai_responses_deleted},
    }
    return res


async def get_fitness_content(
    request: Request,
    db: Session,
):

    query = db.query(models.FitnessContent)

    fitness_content_all = query.all()
    fitness_content_all = (
        [new_data.to_dict() for new_data in fitness_content_all]
        if fitness_content_all
        else fitness_content_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fitness_content_all": fitness_content_all},
    }
    return res


async def get_fitness_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FitnessContent)
    query = query.filter(and_(models.FitnessContent.id == id))

    fitness_content_one = query.first()

    fitness_content_one = (
        (
            fitness_content_one.to_dict()
            if hasattr(fitness_content_one, "to_dict")
            else vars(fitness_content_one)
        )
        if fitness_content_one
        else fitness_content_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fitness_content_one": fitness_content_one},
    }
    return res


async def post_fitness_content(
    request: Request,
    db: Session,
    raw_data: schemas.PostFitnessContent,
):
    content_type: str = raw_data.content_type
    name: str = raw_data.name
    description: str = raw_data.description
    bmi_category: str = raw_data.bmi_category
    duration: str = raw_data.duration
    benefits: str = raw_data.benefits
    image: str = raw_data.image
    sets: Union[int, float] = raw_data.sets
    reps: Union[int, float] = raw_data.reps
    breakfast: str = raw_data.breakfast
    lunch: str = raw_data.lunch
    dinner: str = raw_data.dinner
    protein: str = raw_data.protein
    beverages: str = raw_data.beverages
    water_intake: str = raw_data.water_intake
    calories: Union[int, float] = raw_data.calories
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "reps": reps,
        "sets": sets,
        "image": image,
        "lunch": lunch,
        "dinner": dinner,
        "protein": protein,
        "benefits": benefits,
        "calories": calories,
        "duration": duration,
        "beverages": beverages,
        "breakfast": breakfast,
        "is_active": is_active,
        "description": description,
        "bmi_category": bmi_category,
        "content_type": content_type,
        "water_intake": water_intake,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_fitness_content = models.FitnessContent(**record_to_be_added)
    db.add(new_fitness_content)
    db.commit()
    db.refresh(new_fitness_content)
    fitness_content_inserted_record = new_fitness_content.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fitness_content_inserted_record": fitness_content_inserted_record},
    }
    return res


async def put_fitness_content_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFitnessContentId,
):
    id: str = raw_data.id
    content_type: str = raw_data.content_type
    name: str = raw_data.name
    description: str = raw_data.description
    bmi_category: str = raw_data.bmi_category
    duration: str = raw_data.duration
    benefits: str = raw_data.benefits
    image: str = raw_data.image
    sets: Union[int, float] = raw_data.sets
    reps: Union[int, float] = raw_data.reps
    breakfast: str = raw_data.breakfast
    lunch: str = raw_data.lunch
    dinner: str = raw_data.dinner
    protein: str = raw_data.protein
    beverages: str = raw_data.beverages
    water_intake: str = raw_data.water_intake
    calories: Union[int, float] = raw_data.calories
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FitnessContent)
    query = query.filter(and_(models.FitnessContent.id == id))
    fitness_content_edited_record = query.first()

    if fitness_content_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "reps": reps,
            "sets": sets,
            "image": image,
            "lunch": lunch,
            "dinner": dinner,
            "protein": protein,
            "benefits": benefits,
            "calories": calories,
            "duration": duration,
            "beverages": beverages,
            "breakfast": breakfast,
            "is_active": is_active,
            "description": description,
            "bmi_category": bmi_category,
            "content_type": content_type,
            "water_intake": water_intake,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(fitness_content_edited_record, key, value)

        db.commit()

        db.refresh(fitness_content_edited_record)

        fitness_content_edited_record = (
            fitness_content_edited_record.to_dict()
            if hasattr(fitness_content_edited_record, "to_dict")
            else vars(fitness_content_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fitness_content_edited_record": fitness_content_edited_record},
    }
    return res


async def get_user_activity_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserActivityLogs)
    query = query.filter(and_(models.UserActivityLogs.id == id))

    user_activity_logs_one = query.first()

    user_activity_logs_one = (
        (
            user_activity_logs_one.to_dict()
            if hasattr(user_activity_logs_one, "to_dict")
            else vars(user_activity_logs_one)
        )
        if user_activity_logs_one
        else user_activity_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_logs_one": user_activity_logs_one},
    }
    return res


async def post_user_activity_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserActivityLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    activity_type: str = raw_data.activity_type
    activity_detail: str = raw_data.activity_detail
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "logged_at_dt": logged_at_dt,
        "activity_type": activity_type,
        "activity_detail": activity_detail,
    }
    new_user_activity_logs = models.UserActivityLogs(**record_to_be_added)
    db.add(new_user_activity_logs)
    db.commit()
    db.refresh(new_user_activity_logs)
    user_activity_logs_inserted_record = new_user_activity_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_activity_logs_inserted_record": user_activity_logs_inserted_record
        },
    }
    return res


async def put_user_activity_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserActivityLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    activity_type: str = raw_data.activity_type
    activity_detail: str = raw_data.activity_detail
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.UserActivityLogs)
    query = query.filter(and_(models.UserActivityLogs.id == id))
    user_activity_logs_edited_record = query.first()

    if user_activity_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "logged_at_dt": logged_at_dt,
            "activity_type": activity_type,
            "activity_detail": activity_detail,
        }.items():
            setattr(user_activity_logs_edited_record, key, value)

        db.commit()

        db.refresh(user_activity_logs_edited_record)

        user_activity_logs_edited_record = (
            user_activity_logs_edited_record.to_dict()
            if hasattr(user_activity_logs_edited_record, "to_dict")
            else vars(user_activity_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_logs_edited_record": user_activity_logs_edited_record},
    }
    return res


async def delete_user_activity_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserActivityLogs)
    query = query.filter(and_(models.UserActivityLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_activity_logs_deleted = record_to_delete.to_dict()
    else:
        user_activity_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_logs_deleted": user_activity_logs_deleted},
    }
    return res


async def put_admins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    email: str = raw_data.email
    administration_id: str = raw_data.administration_id
    security_key_hash: str = raw_data.security_key_hash
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Admins)
    query = query.filter(and_(models.Admins.id == id))
    admins_edited_record = query.first()

    if admins_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "email": email,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "updated_at_dt": updated_at_dt,
            "administration_id": administration_id,
            "security_key_hash": security_key_hash,
        }.items():
            setattr(admins_edited_record, key, value)

        db.commit()

        db.refresh(admins_edited_record)

        admins_edited_record = (
            admins_edited_record.to_dict()
            if hasattr(admins_edited_record, "to_dict")
            else vars(admins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admins_edited_record": admins_edited_record},
    }
    return res


async def delete_admins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Admins)
    query = query.filter(and_(models.Admins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admins_deleted = record_to_delete.to_dict()
    else:
        admins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admins_deleted": admins_deleted},
    }
    return res


async def delete_fitness_content_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FitnessContent)
    query = query.filter(and_(models.FitnessContent.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fitness_content_deleted = record_to_delete.to_dict()
    else:
        fitness_content_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fitness_content_deleted": fitness_content_deleted},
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


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    username: str = raw_data.username
    gender: str = raw_data.gender
    dob: str = raw_data.dob
    mobile: str = raw_data.mobile
    bio: str = raw_data.bio
    profile_image: str = raw_data.profile_image
    avatar: str = raw_data.avatar
    join_date: str = convert_to_datetime(raw_data.join_date)
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    status: str = raw_data.status
    bmi_category: str = raw_data.bmi_category
    theme_preference: str = raw_data.theme_preference
    remember_me_token: str = raw_data.remember_me_token
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "dob": dob,
        "avatar": avatar,
        "gender": gender,
        "mobile": mobile,
        "status": status,
        "user_id": user_id,
        "username": username,
        "full_name": full_name,
        "join_date": join_date,
        "bmi_category": bmi_category,
        "last_login_dt": last_login_dt,
        "profile_image": profile_image,
        "updated_at_dt": updated_at_dt,
        "theme_preference": theme_preference,
        "remember_me_token": remember_me_token,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    username: str = raw_data.username
    gender: str = raw_data.gender
    dob: str = raw_data.dob
    mobile: str = raw_data.mobile
    bio: str = raw_data.bio
    profile_image: str = raw_data.profile_image
    avatar: str = raw_data.avatar
    join_date: str = convert_to_datetime(raw_data.join_date)
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    status: str = raw_data.status
    bmi_category: str = raw_data.bmi_category
    theme_preference: str = raw_data.theme_preference
    remember_me_token: str = raw_data.remember_me_token
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "dob": dob,
            "avatar": avatar,
            "gender": gender,
            "mobile": mobile,
            "status": status,
            "user_id": user_id,
            "username": username,
            "full_name": full_name,
            "join_date": join_date,
            "bmi_category": bmi_category,
            "last_login_dt": last_login_dt,
            "profile_image": profile_image,
            "updated_at_dt": updated_at_dt,
            "theme_preference": theme_preference,
            "remember_me_token": remember_me_token,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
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
            """NXT3PZpgH7nMz8wpoHxGUgW_-daywC-9opwHoq_wk7U=""",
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
