from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.detector import calculate_risk_score, calculate_phishability_index
from app.ml_model import predict_text
from app.schemas import URLRequest
from app.safebrowsing import check_google_safe_browsing

app = FastAPI()

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScamReport(BaseModel):
    url: str
    scam_type: str
    description: str

@app.post("/predict")
async def predict(data: URLRequest):
    url = data.url

    # Run all checks
    heuristic = calculate_risk_score(url) or {"risk_score": 0.0, "reason": "Heuristic skipped"}
    ml = predict_text(url)
    phish = calculate_phishability_index(url)
    google_result = check_google_safe_browsing(url)

    trusted_domains = ["meesho.com", "google.com", "flipkart.com", "openai.com", "microsoft.com"]
    domain = url.split("//")[-1].split("/")[0].split("@")[-1].lower()

    # Decision logic
    if "@" in url:
        is_scam = True
        reasons = ["⚠️ '@' symbol in URL — possible impersonation."]
    elif any(t in domain for t in trusted_domains):
        is_scam = False
        reasons = ["✅ Whitelisted trusted domain."]
    elif google_result.get("is_safe") is False:
        is_scam = True
        reasons = ["Flagged by trusted security source."]
    else:
        is_scam = (
            ml == "scam"
            or heuristic.get("risk_score", 0.0) >= 0.5
            or (phish["phishability_score"] >= 70 and phish["danger_level"] == "High")
        )
        reasons = []
        if ml == "scam":
            reasons.append("ML flagged as scam.")
        if heuristic.get("risk_score", 0.0) >= 0.5:
            reasons.append(f"High risk score: {heuristic['risk_score']}")
        if phish["phishability_score"] >= 70 and phish["danger_level"] == "High":
            reasons.append("Phishability indicates high danger.")
        if google_result.get("is_safe") is None:
            reasons.append("Google check unavailable.")

    return {
        "url": url,
        "is_scam": is_scam,
        "risk_score": heuristic.get("risk_score", 0.0),
        "ml_prediction": ml,
        "phishability_index": phish,
        "reason": f"ML: {ml}. Heuristic: {heuristic['reason']}",
        "final_reason": " ".join(reasons),
        "gsb_used": google_result.get("is_safe") is not None,  # optional backend hint
        # Do NOT send `google_result['reason']` directly to frontend
    }


@app.post("/report")
async def report_scam(data: ScamReport):
    print(f"\n📩 Scam Reported:\nURL: {data.url}\nType: {data.scam_type}\nDesc: {data.description}\n")
    return {"message": "Scam report received. Thank you!"}
