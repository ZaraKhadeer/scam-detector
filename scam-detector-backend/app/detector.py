import tldextract
import socket
import whois
from datetime import datetime

def calculate_risk_score(url: str) -> dict:
    reasons = []
    risk = 0.0

    try:
        # 1. Suspicious keywords
        suspicious_keywords = ["login", "free", "winner", "prize", "verify", "bank", "secure"]
        if any(word in url.lower() for word in suspicious_keywords):
            risk += 0.1
            reasons.append("URL contains suspicious keywords.")

        # 2. No HTTPS
        if not url.startswith("https"):
            risk += 0.15
            reasons.append("URL does not use HTTPS.")

        # 3. '@' in URL
        if "@" in url:
            risk += 0.3
            reasons.append("URL contains '@' — may be faking real domain.")

        # 4. Suspicious TLDs
        tld = tldextract.extract(url).suffix
        shady_tlds = ["xyz", "click", "top", "tk", "ml", "ga", "cf", "gq", "ru", "cyou", "weeblysite"]
        if tld in shady_tlds:
            risk += 0.15
            reasons.append(f"Suspicious domain extension '.{tld}'")

        # 5. WHOIS age check
        domain = tldextract.extract(url).registered_domain
        socket.setdefaulttimeout(2)
        w = whois.whois(domain)

        if w.creation_date:
            creation = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
            age_days = (datetime.now() - creation).days
            if age_days < 180:
                risk += 0.2
                reasons.append("Domain is very new.")
    except Exception:
        risk += 0.1
        reasons.append("Could not verify domain age.")

    risk = min(risk, 1.0)
    return {
        "risk_score": round(risk, 2),
        "reason": "; ".join(reasons) or "No major red flags."
    }

def calculate_phishability_index(url: str) -> dict:
    score = 0
    triggers = []

    bait_words = [
        "free", "login", "verify", "secure", "urgent", "claim", "gift", "bonus",
        "offer", "win", "update", "account", "password", "signin"
    ]
    for word in bait_words:
        if word in url.lower():
            score += 8
            triggers.append(f"Contains '{word}'")

    ext = tldextract.extract(url)
    shady_tlds = ["xyz", "click", "top", "tk", "ml", "ga", "cf", "gq", "ru", "cyou", "weeblysite"]
    if ext.suffix in shady_tlds:
        score += 12
        triggers.append(f"Uses suspicious TLD '.{ext.suffix}'")

    if "@" in url:
        score += 25
        triggers.append("Uses '@' to disguise domain")

    if url.count('-') > 3:
        score += 8
        triggers.append("Too many hyphens")

    if '%' in url or len(url) > 100:
        score += 10
        triggers.append("Encoded characters or overly long URL")

    known_brands = ["paypal", "amazon", "bank", "microsoft", "apple", "meesho"]
    for brand in known_brands:
        if brand in url.lower():
            score += 10
            triggers.append(f"Impersonates brand '{brand}'")

    score = min(score, 100)

    if score >= 80:
        danger = "High"
    elif score >= 50:
        danger = "Moderate"
    else:
        danger = "Low"

    return {
        "phishability_score": score,
        "danger_level": danger,
        "triggers": triggers
    }
