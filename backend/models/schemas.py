from pydantic import BaseModel
from typing import Any, Optional


class ReplyRequest(BaseModel):
    collection: str
    id: str
    thread: list[dict[str, Any]] = []
    post: Optional[dict[str, Any]] = None
    business: Optional[str] = "gomax"
    context: Optional[str] = None


class NudgeRequest(BaseModel):
    agent: Optional[str] = None
    payload: Optional[dict[str, Any]] = None


class IgRequest(BaseModel):
    account: Optional[str] = None
    postId: Optional[str] = None
    workspace_id: Optional[str] = "gomax"
    code: Optional[str] = None


class AdminCreateWorkspace(BaseModel):
    id: str
    name: str
    logo: Optional[str] = None


class AdminInviteUser(BaseModel):
    email: str
    role: str = "team"
    workspace_id: str = "gomax"
