from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.app.db.session import get_db

router = APIRouter(tags=["Health & Readiness"])

@router.get("/health", status_code=status.HTTP_200_OK)
def health_check(response: Response, db: Session = Depends(get_db)):
    """Health check endpoint to verify backend service and database connectivity."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "status": "unhealthy",
            "service": "FinPilot AI Backend",
            "version": "1.0.0",
            "database": "unavailable",
        }

    return {
        "status": "healthy",
        "service": "FinPilot AI Backend",
        "version": "1.0.0",
        "database": "ok",
    }
