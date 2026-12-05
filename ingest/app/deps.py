from __future__ import annotations

import hmac
from dataclasses import dataclass
from typing import Optional, Tuple

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from . import crud
from .config import Settings, get_settings
from .db import get_db
from .models import Project


def _bearer(authorization: Optional[str]) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Missing or malformed Authorization header"
        )
    token = authorization[len("Bearer "):].strip()
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing API key")
    return token


def _is_viewer_token(token: str, settings: Settings) -> bool:
    expected = settings.viewer_service_token
    return bool(expected) and hmac.compare_digest(token.encode(), expected.encode())


@dataclass
class ViewerUser:
    """A signed-in viewer user, vouched for by the viewer's server-side token."""

    email: str


async def get_viewer_user(
    authorization: Optional[str] = Header(default=None),
    x_viewer_email: Optional[str] = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> ViewerUser:
    """Account-level auth: only the Next.js viewer (holding the service token)
    may call these, on behalf of the Auth.js-verified `X-Viewer-Email`."""
    if not _is_viewer_token(_bearer(authorization), settings):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    if not x_viewer_email:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Missing X-Viewer-Email")
    return ViewerUser(email=x_viewer_email.strip().lower())


async def require_viewer_service(
    authorization: Optional[str] = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    if not _is_viewer_token(_bearer(authorization), settings):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")


MANAGER_ROLES = ("owner", "admin")
_READ_METHODS = ("GET", "HEAD", "OPTIONS")


async def authorize_project(
    db: AsyncSession, *, project_id: str, email: str, write: bool
) -> Tuple[Project, str]:
    """The one place that decides what a signed-in user may do with a project.

    Outsiders get the same 404 as a missing project, so ids can't be probed.
    """
    found = await crud.get_project_and_role(db, project_id=project_id, email=email)
    if found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    if write and found[1] not in MANAGER_ROLES:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Your role is read-only")
    return found


async def get_current_project(
    request: Request,
    authorization: Optional[str] = Header(default=None),
    x_viewer_email: Optional[str] = Header(default=None),
    x_project_id: Optional[str] = Header(default=None),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Project:
    """Resolve the calling project -- the multi-tenancy boundary (CLAUDE.md §7).

    Two ways in, both `Authorization: Bearer <token>`:
    - a project API key (SDK, CLI, CI gate): looked up by sha256 digest;
    - the viewer service token plus `X-Viewer-Email`/`X-Project-Id`: the
      user must be its owner or a member. Viewers may only make read
      requests.
    """
    token = _bearer(authorization)

    if _is_viewer_token(token, settings):
        if not x_viewer_email or not x_project_id:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Missing X-Viewer-Email or X-Project-Id"
            )
        project, _ = await authorize_project(
            db,
            project_id=x_project_id,
            email=x_viewer_email.strip().lower(),
            write=request.method not in _READ_METHODS,
        )
        return project

    project = await crud.get_project_by_api_key(db, token)
    if project is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid API key")
    return project
