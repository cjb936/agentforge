"""
OAuth authentication routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional
import httpx
import structlog

from core.config import settings
from core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()
logger = structlog.get_logger()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@router.get("/providers")
async def list_oauth_providers():
    """List available OAuth providers"""
    return {
        "providers": [
            {
                "id": "google",
                "name": "Google",
                "auth_url": f"/api/v1/oauth/google/authorize",
                "icon": "🔵"
            },
            {
                "id": "github",
                "name": "GitHub",
                "auth_url": f"/api/v1/oauth/github/authorize",
                "icon": "🐙"
            },
            {
                "id": "microsoft",
                "name": "Microsoft",
                "auth_url": f"/api/v1/oauth/microsoft/authorize",
                "icon": "🪟"
            }
        ]
    }


@router.get("/{provider}/authorize")
async def oauth_authorize(provider: str):
    """Initiate OAuth flow"""
    providers = {
        "google": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": f"{settings.FRONTEND_URL}/oauth/callback",
            "scope": "openid email profile",
            "auth_url": "https://accounts.google.com/o/oauth2/v2/auth"
        },
        "github": {
            "client_id": settings.GITHUB_CLIENT_ID,
            "redirect_uri": f"{settings.FRONTEND_URL}/oauth/callback",
            "scope": "user:email",
            "auth_url": "https://github.com/login/oauth/authorize"
        },
        "microsoft": {
            "client_id": settings.MICROSOFT_CLIENT_ID,
            "redirect_uri": f"{settings.FRONTEND_URL}/oauth/callback",
            "scope": "openid email profile",
            "auth_url": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
        }
    }
    
    if provider not in providers:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"OAuth provider '{provider}' not supported"
        )
    
    config = providers[provider]
    auth_url = f"{config['auth_url']}?client_id={config['client_id']}&redirect_uri={config['redirect_uri']}&scope={config['scope']}&response_type=code"
    
    return {
        "auth_url": auth_url,
        "provider": provider
    }


@router.post("/{provider}/callback")
async def oauth_callback(
    provider: str, 
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """Handle OAuth callback"""
    from core.security import create_access_token
    from datetime import timedelta
    from sqlalchemy import select
    from models.user import User
    from api.routes.auth import get_password_hash
    
    providers = {
        "google": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "token_url": "https://oauth2.googleapis.com/token",
            "user_info_url": "https://www.googleapis.com/oauth2/v2/userinfo"
        },
        "github": {
            "client_id": settings.GITHUB_CLIENT_ID,
            "client_secret": settings.GITHUB_CLIENT_SECRET,
            "token_url": "https://github.com/login/oauth/access_token",
            "user_info_url": "https://api.github.com/user"
        },
        "microsoft": {
            "client_id": settings.MICROSOFT_CLIENT_ID,
            "client_secret": settings.MICROSOFT_CLIENT_SECRET,
            "token_url": "https://login.microsoftonline.com/common/oauth2/v2.0/token",
            "user_info_url": "https://graph.microsoft.com/v1.0/me"
        }
    }
    
    if provider not in providers:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"OAuth provider '{provider}' not supported"
        )
    
    config = providers[provider]
    
    # Exchange code for access token
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            config["token_url"],
            data={
                "client_id": config["client_id"],
                "client_secret": config["client_secret"],
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": f"{settings.FRONTEND_URL}/oauth/callback"
            },
            headers={"Accept": "application/json"}
        )
        
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to exchange OAuth code"
            )
        
        token_data = token_response.json()
        access_token = token_data.get("access_token")
        
        # Get user info
        user_response = await client.get(
            config["user_info_url"],
            headers={"Authorization": f"Bearer {access_token}"}
        )
        user_data = user_response.json()
    
    # Get or create user
    email = user_data.get("email") or user_data.get("login") or user_data.get("userPrincipalName")
    name = user_data.get("name") or user_data.get("login") or user_data.get("displayName")
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not retrieve user email from OAuth provider"
        )
    
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    if not user:
        # Create new user
        user = User(
            email=email,
            name=name,
            hashed_password=get_password_hash("oauth_user"),  # Random password for OAuth users
            is_active=True,
            is_verified=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    # Generate JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    jwt_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": jwt_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "user_id": str(user.id),
            "email": user.email,
            "name": user.name
        }
    }

