"""Small input validators shared by the routers."""
from __future__ import annotations

import re

from fastapi import HTTPException, status

EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s.]+(\.[^@\s.]+)+$")
ACCOUNT_ID = re.compile(r"^[a-z0-9_-]{1,20}$")
COLLECTION = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,40}$")
DOC_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:\-]{0,120}$")


def clean_email(value: str) -> str:
    email = (value or "").strip().lower()
    if not EMAIL.match(email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="That doesn't look like an email address.")
    return email


def clean_account_id(value: str) -> str:
    account = (value or "").strip()
    if not ACCOUNT_ID.match(account):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown account.")
    return account


def clean_collection(value: str) -> str:
    collection = (value or "").strip()
    if not COLLECTION.match(collection):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown collection.")
    return collection


def clean_doc_id(value: str) -> str:
    doc_id = (value or "").strip()
    if not DOC_ID.match(doc_id):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown document.")
    return doc_id
