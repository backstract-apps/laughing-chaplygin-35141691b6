from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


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


async def get_registrations(request: Request, db: Session):

    query = db.query(models.Registrations)

    registrations_all = query.all()
    registrations_all = (
        [new_data.to_dict() for new_data in registrations_all]
        if registrations_all
        else registrations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"registrations_all": registrations_all},
    }
    return res


async def get_registrations_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Registrations)
    query = query.filter(and_(models.Registrations.id == id))

    registrations_one = query.first()

    registrations_one = (
        (
            registrations_one.to_dict()
            if hasattr(registrations_one, "to_dict")
            else vars(registrations_one)
        )
        if registrations_one
        else registrations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"registrations_one": registrations_one},
    }
    return res


async def post_registrations(
    request: Request,
    db: Session,
    raw_data: schemas.PostRegistrations,
):
    full_name: str = raw_data.full_name
    email: str = raw_data.email
    company_name: str = raw_data.company_name
    job_role: str = raw_data.job_role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "job_role": job_role,
        "full_name": full_name,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
    }
    new_registrations = models.Registrations(**record_to_be_added)
    db.add(new_registrations)
    db.commit()
    # db.refresh(new_registrations)
    registrations_inserted_record = new_registrations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"registrations_inserted_record": registrations_inserted_record},
    }
    return res


async def put_registrations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRegistrationsId,
):
    id: Union[int, float] = raw_data.id
    full_name: str = raw_data.full_name
    email: str = raw_data.email
    company_name: str = raw_data.company_name
    job_role: str = raw_data.job_role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Registrations)
    query = query.filter(and_(models.Registrations.id == id))
    registrations_edited_record = query.first()

    if registrations_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "job_role": job_role,
            "full_name": full_name,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(registrations_edited_record, key, value)

        db.commit()

        # db.refresh(registrations_edited_record)

        registrations_edited_record = (
            registrations_edited_record.to_dict()
            if hasattr(registrations_edited_record, "to_dict")
            else vars(registrations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"registrations_edited_record": registrations_edited_record},
    }
    return res


async def delete_registrations_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Registrations)
    query = query.filter(and_(models.Registrations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        registrations_deleted = record_to_delete.to_dict()
    else:
        registrations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"registrations_deleted": registrations_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "username": username,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    username: str = raw_data.username
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "username": username,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
):

    # define client

    try:
        print(f"callback: {request}")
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

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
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

    secret_key = """L2SWzo2DTVBzmQRb8MDs86oLkL52J3nDhtsq5qu59ng="""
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


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYXVteWEuc2luZ2hAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogIjI4Mjk4MDE5MzE5NzRjMmVhMjcxYjFjYzIxNWEyYjY0IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjI4Mjk4MDE5MzE5NzRjMmVhMjcxYjFjYzIxNWEyYjY0IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc0NTE1MDIxLCAiZXhwaXJ5X3RpbWUiOiAxNzc0NTE1MDIxfYKOyodPoqxkS2Yzei499Kjf9i1PJ9trZH1qOaYZKqPDa6qVvzWbTm5e28Tevagr2FiHIN3Rq2ruLZSNohM84QQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "http://local.backstract.io/sigma/api/v1/sso/auth/google/login?collection_id=coll_9a3697e7592249a4ba5ea617b1f1fb20",
                    headers=headers,
                )

            res.raise_for_status()
            print(res.json())

        google_login()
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
    id: Union[int, float] = raw_data.id
    username: str = raw_data.username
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

    record_to_be_added = {
        "id": id,
        "email": email,
        "password": encrypt_pass,
        "username": username,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
