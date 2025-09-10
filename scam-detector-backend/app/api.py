from fastapi import APIRouter
from app.schemas import URLRequest, ScanResult
from app.ml_model import predict_text
router = APIRouter()

@router.post("/scan-url", response_model=ScanResult)
def scan_url(payload: URLRequest):
    prediction = predict_text(payload.url)
    is_scam = prediction.lower() == "scam"  # Adjust if label is different

    return {
        "url": payload.url,
        "risk_score": 1.0 if is_scam else 0.0,
        "is_scam": is_scam,
        "reason": f"Predicted label: {prediction}"
    }
