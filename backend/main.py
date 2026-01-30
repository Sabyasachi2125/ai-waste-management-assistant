"""
Main FastAPI Application for AI Waste Management & Recycling Assistant
Provides REST API endpoints for waste analysis and management
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn
import logging

from agent import WasteAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Waste Management & Recycling Assistant",
    description="Intelligent system for waste classification, recycling guidance, and sustainability education",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the waste management agent
agent = WasteAgent()

# Pydantic models for request/response validation
class WasteAnalysisRequest(BaseModel):
    """Request model for waste analysis"""
    waste_description: str
    location: str = "urban"
    user_id: str = "default"
    include_image: bool = False
    image_data: Optional[str] = None  # Base64 encoded image (optional)

class WasteAnalysisResponse(BaseModel):
    """Response model for waste analysis"""
    waste_item: str
    category: str
    recyclable: bool
    bin_type: str
    explanation: str
    tips: list
    environmental_impact: str
    points: Dict[str, Any]
    nearby_centers: list
    confidence: float
    timestamp: str

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str
    version: str

# API Endpoints

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - welcome message"""
    return {
        "message": "Welcome to AI Waste Management & Recycling Assistant API",
        "version": "1.0.0",
        "documentation": "/docs"
    }

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="API is running successfully",
        version="1.0.0"
    )

@app.post("/analyze-waste", response_model=WasteAnalysisResponse, tags=["Analysis"])
async def analyze_waste(request: WasteAnalysisRequest):
    """
    Analyze waste item and provide comprehensive guidance
    
    Args:
        request: Waste analysis request containing description and context
        
    Returns:
        Comprehensive waste analysis including classification, guidance, and scoring
    """
    try:
        logger.info(f"Processing waste analysis request: {request.waste_description}")
        
        # Validate input
        if not request.waste_description or len(request.waste_description.strip()) == 0:
            raise HTTPException(status_code=400, detail="Waste description cannot be empty")
        
        if len(request.waste_description) > 500:
            raise HTTPException(status_code=400, detail="Waste description too long (max 500 characters)")
        
        # Process the analysis
        result = agent.analyze_waste(
            waste_description=request.waste_description.strip(),
            location=request.location.lower(),
            user_id=request.user_id
        )
        
        logger.info(f"Analysis completed successfully for: {request.waste_description}")
        
        # Return structured response
        return WasteAnalysisResponse(**result)
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error processing waste analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/leaderboard", tags=["Gamification"])
async def get_leaderboard(top_n: int = 10):
    """
    Get leaderboard of top users by points
    
    Args:
        top_n: Number of top users to return (default: 10)
        
    Returns:
        List of top users with their scores
    """
    try:
        if top_n <= 0 or top_n > 100:
            raise HTTPException(status_code=400, detail="top_n must be between 1 and 100")
        
        leaderboard = agent.scorer.get_leaderboard(top_n)
        
        return {
            "leaderboard": [
                {"rank": i+1, "user_id": user_id, "points": points}
                for i, (user_id, points) in enumerate(leaderboard)
            ],
            "total_users": len(agent.scorer.user_scores)
        }
        
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/user-stats/{user_id}", tags=["Gamification"])
async def get_user_stats(user_id: str):
    """
    Get detailed statistics for a specific user
    
    Args:
        user_id: User identifier
        
    Returns:
        User statistics including points, streak, rank, and achievements
    """
    try:
        if not user_id or len(user_id.strip()) == 0:
            raise HTTPException(status_code=400, detail="User ID cannot be empty")
        
        stats = agent.scorer.get_user_stats(user_id.strip())
        
        return {
            "user_id": user_id,
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Error fetching user stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/categories", tags=["Reference"])
async def get_waste_categories():
    """Get list of all waste categories"""
    return {
        "categories": [
            {"name": "Organic", "description": "Biodegradable kitchen and garden waste"},
            {"name": "Plastic", "description": "Plastic bottles, containers, and packaging"},
            {"name": "Paper", "description": "Newspapers, cardboard, and paper products"},
            {"name": "Metal", "description": "Aluminum cans, steel containers, and metals"},
            {"name": "Glass", "description": "Glass bottles and jars"},
            {"name": "Electronic", "description": "Batteries, phones, computers, and electronics"},
            {"name": "Hazardous", "description": "Chemicals, paints, medical waste, and toxic materials"},
            {"name": "Textile", "description": "Clothing, fabrics, and textile items"}
        ]
    }

@app.get("/bins", tags=["Reference"])
async def get_bin_types():
    """Get information about different bin types"""
    return {
        "bin_types": [
            {
                "type": "Wet/Organic",
                "description": "For biodegradable organic waste like food scraps and yard waste",
                "color": "Green/Brown",
                "examples": ["Fruit peels", "Vegetable scraps", "Coffee grounds"]
            },
            {
                "type": "Dry/Recyclable",
                "description": "For clean, dry recyclable materials",
                "color": "Blue",
                "examples": ["Plastic bottles", "Newspapers", "Aluminum cans"]
            },
            {
                "type": "Hazardous",
                "description": "For dangerous materials requiring special handling",
                "color": "Red/Orange",
                "examples": ["Batteries", "Paint", "Chemicals"]
            },
            {
                "type": "Landfill",
                "description": "For non-recyclable, non-hazardous waste",
                "color": "Black/Gray",
                "examples": ["Diapers", "Ceramics", "Styrofoam"]
            }
        ]
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint not found", "message": "The requested resource was not found"}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {"error": "Internal server error", "message": "An unexpected error occurred"}

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info("Starting AI Waste Management API...")
    logger.info("Waste agent initialized successfully")
    logger.info("API is ready to serve requests")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Shutting down AI Waste Management API...")

# Main execution
if __name__ == "__main__":
    print("Starting AI Waste Management & Recycling Assistant API...")
    print("Access documentation at: http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )