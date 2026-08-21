from fastapi import APIRouter

router = APIRouter(prefix="/uploads", tags=["uploads"])

@router.get("/status")
async def uploads_status():
    return {"status": "Uploads router initialized"}
