"""
AVC Valuation Engine Service - Simplified version (no Redis required)
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
import json
import hashlib

app = FastAPI(
    title="AVC Valuation Engine",
    description="Vehicle valuation aggregation from multiple sources",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory cache (in production, use Redis)
cache = {}

# Mock vehicle database
VEHICLE_DB = {
    "WP0AB2A9XKS123456": {
        "make": "Porsche",
        "model": "911",
        "year": 1989,
        "tier": "A",
        "base_value": 100000
    },
    "JH4KA3240HC123456": {
        "make": "Acura",
        "model": "NSX",
        "year": 1995,
        "tier": "B",
        "base_value": 85000
    },
    "ZFFSG17A4J0123456": {
        "make": "Ferrari",
        "model": "Testarossa",
        "year": 1987,
        "tier": "S",
        "base_value": 175000
    },
    "SCFHDDAJ6BG123456": {
        "make": "Aston Martin",
        "model": "DB9",
        "year": 2005,
        "tier": "B",
        "base_value": 45000
    },
    "1G1YY22GXY5123456": {
        "make": "Chevrolet",
        "model": "Corvette",
        "year": 2000,
        "tier": "C",
        "base_value": 35000
    }
}

class ValuationSource(BaseModel):
    source: str
    value: float
    currency: str = "USD"
    weight: float
    confidence_score: float
    last_updated: str
    sample_size: Optional[int] = None

class ValuationResponse(BaseModel):
    vin: str
    composite_value: float
    confidence_score: float
    valuation_date: str
    sources: List[ValuationSource]
    market_trend: str
    historical_volatility: float

def calculate_market_trend(vin: str) -> str:
    """Calculate market trend based on historical data"""
    hash_val = int(hashlib.md5(vin.encode()).hexdigest(), 16)
    trends = ["appreciating", "stable", "stable", "appreciating", "depreciating"]
    return trends[hash_val % len(trends)]

def fetch_hagerty_valuation(vin: str, vehicle: dict) -> Optional[dict]:
    """Fetch valuation from Hagerty (mock)"""
    base = vehicle["base_value"]
    hash_val = int(hashlib.md5(vin.encode()).hexdigest(), 16)
    value = base * (0.95 + (hash_val % 10) / 100)
    return {
        "source": "hagerty",
        "value": round(value, 2),
        "confidence_score": 0.90,
        "sample_size": 15,
        "weight": 0.30
    }

def fetch_bat_valuation(vin: str, vehicle: dict) -> Optional[dict]:
    """Fetch valuation from Bring-a-Trailer (mock)"""
    base = vehicle["base_value"]
    hash_val = int(hashlib.md5(vin.encode()).hexdigest(), 16)
    value = base * (1.02 + (hash_val % 15) / 100)
    return {
        "source": "bring_a_trailer",
        "value": round(value, 2),
        "confidence_score": 0.85,
        "sample_size": 8,
        "weight": 0.40
    }

def fetch_auction_valuation(vin: str, vehicle: dict) -> Optional[dict]:
    """Fetch valuation from auction results (mock)"""
    base = vehicle["base_value"]
    hash_val = int(hashlib.md5(vin.encode()).hexdigest(), 16)
    value = base * (0.98 + (hash_val % 8) / 100)
    return {
        "source": "auction",
        "value": round(value, 2),
        "confidence_score": 0.80,
        "sample_size": 5,
        "weight": 0.25
    }

def calculate_composite(sources: List[dict]) -> tuple:
    """Calculate weighted composite valuation"""
    total_weight = 0
    weighted_sum = 0
    
    for source in sources:
        adjusted_weight = source["weight"] * source["confidence_score"]
        weighted_sum += source["value"] * adjusted_weight
        total_weight += adjusted_weight
    
    if total_weight == 0:
        return 0, 0
    
    composite = weighted_sum / total_weight
    avg_confidence = sum(s["confidence_score"] for s in sources) / len(sources)
    source_factor = min(1.0, len(sources) * 0.3)
    confidence = avg_confidence * source_factor
    
    return round(composite, 2), round(confidence, 2)

@app.get("/api/v1/valuations/{vin}", response_model=ValuationResponse)
async def get_valuation(vin: str, refresh: bool = False):
    """
    Get composite valuation for a vehicle
    """
    vin = vin.upper()
    
    # Check cache first
    cache_key = f"valuation:{vin}"
    if not refresh and cache_key in cache:
        return cache[cache_key]
    
    # Get vehicle data
    vehicle = VEHICLE_DB.get(vin)
    if not vehicle:
        vehicle = {
            "make": "Unknown",
            "model": "Unknown",
            "year": 1990,
            "tier": "C",
            "base_value": 50000
        }
    
    # Fetch from all sources
    sources = []
    
    hagerty = fetch_hagerty_valuation(vin, vehicle)
    if hagerty:
        sources.append(hagerty)
    
    bat = fetch_bat_valuation(vin, vehicle)
    if bat:
        sources.append(bat)
    
    auction = fetch_auction_valuation(vin, vehicle)
    if auction:
        sources.append(auction)
    
    # Calculate composite
    composite_value, confidence = calculate_composite(sources)
    
    # Determine market trend
    market_trend = calculate_market_trend(vin)
    
    # Build response
    now = datetime.utcnow()
    response = ValuationResponse(
        vin=vin,
        composite_value=composite_value,
        confidence_score=confidence,
        valuation_date=now.isoformat(),
        sources=[
            ValuationSource(
                source=s["source"],
                value=s["value"],
                weight=s["weight"],
                confidence_score=s["confidence_score"],
                last_updated=now.isoformat(),
                sample_size=s.get("sample_size")
            )
            for s in sources
        ],
        market_trend=market_trend,
        historical_volatility=0.05
    )
    
    # Cache result (7 days)
    cache[cache_key] = response
    
    return response

@app.get("/api/v1/valuations/{vin}/history")
async def get_valuation_history(vin: str):
    """Get valuation history for a vehicle"""
    vin = vin.upper()
    vehicle = VEHICLE_DB.get(vin, {"base_value": 50000})
    base = vehicle["base_value"]
    
    history = []
    for i in range(12):
        date = datetime.utcnow() - timedelta(days=30*i)
        hash_val = int(hashlib.md5((vin + str(i)).encode()).hexdigest(), 16)
        value = base * (0.9 + (i * 0.02) + (hash_val % 10) / 100)
        history.append({
            "date": date.strftime("%Y-%m-%d"),
            "value": round(value, 2),
            "source": "composite"
        })
    
    return {
        "vin": vin,
        "history": history
    }

@app.post("/api/v1/valuations/batch")
async def batch_valuation(vins: List[str]):
    """Get valuations for multiple VINs"""
    results = []
    for vin in vins:
        try:
            valuation = await get_valuation(vin)
            results.append({"vin": vin, "status": "success", "data": valuation.dict()})
        except Exception as e:
            results.append({"vin": vin, "status": "error", "error": str(e)})
    
    return {
        "processed": len(results),
        "successful": sum(1 for r in results if r["status"] == "success"),
        "results": results
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "valuation-engine", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
