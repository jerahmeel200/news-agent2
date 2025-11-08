"""
AI News Agent - FastAPI Application
Fetches latest news headlines and summarizes them using Google Gemini
"""

import os
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import httpx
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI News Agent",
    description="An AI agent that fetches latest news headlines and summarizes them",
    version="1.0.0"
)

# CORS middleware for telex.im integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")  # Options: gemini-1.5-flash, gemini-1.5-pro
NEWS_API_URL = "https://newsapi.org/v2/top-headlines"

# Initialize Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY not set. Summarization will not work.")


# Pydantic models
class NewsRequest(BaseModel):
    """Request model for news fetching"""
    query: Optional[str] = Field(None, description="Search query for news")
    category: Optional[str] = Field(None, description="News category (business, entertainment, general, health, science, sports, technology)")
    country: Optional[str] = Field("us", description="Country code (default: us)")
    page_size: Optional[int] = Field(10, description="Number of articles to fetch")


class TelexMessage(BaseModel):
    """Model for telex.im incoming messages"""
    message: str = Field(..., description="User message")
    user_id: Optional[str] = Field(None, description="User ID")
    chat_id: Optional[str] = Field(None, description="Chat ID")


class NewsArticle(BaseModel):
    """News article model"""
    title: str
    description: Optional[str]
    url: Optional[str]
    publishedAt: Optional[str]
    source: Optional[str]


class NewsResponse(BaseModel):
    """Response model for news"""
    articles: List[NewsArticle]
    total: int
    query: Optional[str] = None


class SummaryResponse(BaseModel):
    """Response model for news summary"""
    summary: str
    articles_count: int
    query: Optional[str] = None


# Helper functions
async def fetch_news(
    query: Optional[str] = None,
    category: Optional[str] = None,
    country: str = "us",
    page_size: int = 10
) -> Dict[str, Any]:
    """
    Fetch news from NewsAPI
    
    Args:
        query: Search query
        category: News category
        country: Country code
        page_size: Number of articles
        
    Returns:
        Dictionary containing news data
    """
    if not NEWS_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="News API key not configured. Please set NEWS_API_KEY environment variable."
        )
    
    if query:
        # Use everything endpoint for queries (doesn't support country parameter)
        params = {
            "apiKey": NEWS_API_KEY,
            "q": query,
            "pageSize": page_size,
            "sortBy": "publishedAt",
            "language": "en"
        }
        url = "https://newsapi.org/v2/everything"
    elif category:
        # Use top-headlines endpoint for categories
        params = {
            "apiKey": NEWS_API_KEY,
            "category": category,
            "country": country,
            "pageSize": page_size
        }
        url = NEWS_API_URL
    else:
        # Default to top-headlines
        params = {
            "apiKey": NEWS_API_KEY,
            "country": country,
            "pageSize": page_size
        }
        url = NEWS_API_URL
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "ok":
                raise HTTPException(
                    status_code=500,
                    detail=f"News API error: {data.get('message', 'Unknown error')}"
                )
            
            return data
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error fetching news: {e}")
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"Failed to fetch news: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching news: {str(e)}"
        )


def summarize_news(articles: List[Dict[str, Any]], query: Optional[str] = None) -> str:
    """
    Summarize news articles using Google Gemini
    
    Args:
        articles: List of article dictionaries
        query: Optional query context
        
    Returns:
        Summary string
    """
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key not configured. Please set GEMINI_API_KEY environment variable."
        )
    
    if not articles:
        return "No news articles found to summarize."
    
    try:
        # Prepare news content
        news_content = []
        for i, article in enumerate(articles[:10], 1):  # Limit to 10 articles
            title = article.get("title", "No title")
            description = article.get("description", "No description")
            source = article.get("source", {}).get("name", "Unknown source")
            news_content.append(f"{i}. {title}\n   Source: {source}\n   {description}\n")
        
        news_text = "\n".join(news_content)
        
        # Create prompt
        if query:
            prompt = f"""Please provide a concise and informative summary of the following news articles related to "{query}".

News Articles:
{news_text}

Please:
1. Identify the main themes and topics
2. Highlight the most important news items
3. Provide a well-structured summary (2-3 paragraphs)
4. Mention key sources

Summary:"""
        else:
            prompt = f"""Please provide a concise and informative summary of the following latest news headlines.

News Articles:
{news_text}

Please:
1. Identify the main themes and topics across these articles
2. Highlight the most important news items
3. Provide a well-structured summary (2-3 paragraphs)
4. Mention key sources

Summary:"""
        
        # Generate summary using Gemini
        # Try available models in order of preference
        models_to_try = [
            GEMINI_MODEL,  # Use configured model first
            
            'gemini-2.5-flash',  # Fast and efficient
           
        ]
        
        # Remove duplicates while preserving order
        models_to_try = list(dict.fromkeys(models_to_try))
        
        last_error = None
        for model_name in models_to_try:
            try:
                logger.info(f"Attempting to use Gemini model: {model_name}")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                logger.info(f"Successfully used model: {model_name}")
                return response.text
            except Exception as e:
                last_error = e
                logger.warning(f"Failed to use model {model_name}: {str(e)}")
                continue
        
        # If all models failed, raise the last error
        raise Exception(f"Failed to generate summary with any available model. Last error: {str(last_error)}")
        
    except Exception as e:
        logger.error(f"Error summarizing news: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error generating summary: {str(e)}"
        )


def process_user_message(message: str) -> Dict[str, Any]:
    """
    Process user message to extract intent and parameters
    
    Args:
        message: User message text
        
    Returns:
        Dictionary with intent and parameters
    """
    message_lower = message.lower().strip()
    
    # Check for category keywords
    categories = {
        "technology": ["tech", "technology", "tech news"],
        "business": ["business", "economy", "financial"],
        "sports": ["sports", "sport"],
        "health": ["health", "medical"],
        "science": ["science", "scientific"],
        "entertainment": ["entertainment", "movie", "music"],
    }
    
    detected_category = None
    for category, keywords in categories.items():
        if any(keyword in message_lower for keyword in keywords):
            detected_category = category
            break
    
    # Check if user wants summary
    wants_summary = any(word in message_lower for word in ["summary", "summarize", "summarise", "brief"])
    
    # Extract query (remove common words)
    query = None
    stop_words = ["get", "fetch", "show", "give", "me", "the", "latest", "news", "about", "on", "summary", "summarize"]
    words = message_lower.split()
    query_words = [w for w in words if w not in stop_words and len(w) > 2]
    if query_words and not detected_category:
        query = " ".join(query_words[:5])  # Limit query length
    
    return {
        "intent": "get_news",
        "wants_summary": wants_summary,
        "category": detected_category,
        "query": query if query else None
    }


# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "AI News Agent",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "news": "/api/news",
            "summary": "/api/news/summary",
            "telex": "/api/telex"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "news_api_configured": bool(NEWS_API_KEY),
        "gemini_configured": bool(GEMINI_API_KEY)
    }


@app.post("/api/news", response_model=NewsResponse)
async def get_news(request: NewsRequest):
    """
    Fetch latest news headlines
    
    Args:
        request: News request parameters
        
    Returns:
        NewsResponse with articles
    """
    try:
        data = await fetch_news(
            query=request.query,
            category=request.category,
            country=request.country,
            page_size=request.page_size
        )
        
        articles = [
            NewsArticle(
                title=article.get("title", "No title"),
                description=article.get("description"),
                url=article.get("url"),
                publishedAt=article.get("publishedAt"),
                source=article.get("source", {}).get("name", "Unknown")
            )
            for article in data.get("articles", [])
        ]
        
        return NewsResponse(
            articles=articles,
            total=data.get("totalResults", len(articles)),
            query=request.query
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_news: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/news/summary", response_model=SummaryResponse)
async def get_news_summary(request: NewsRequest):
    """
    Fetch and summarize news
    
    Args:
        request: News request parameters
        
    Returns:
        SummaryResponse with summarized news
    """
    try:
        data = await fetch_news(
            query=request.query,
            category=request.category,
            country=request.country,
            page_size=request.page_size
        )
        
        articles = data.get("articles", [])
        if not articles:
            return SummaryResponse(
                summary="No news articles found.",
                articles_count=0,
                query=request.query
            )
        
        summary = summarize_news(articles, request.query)
        
        return SummaryResponse(
            summary=summary,
            articles_count=len(articles),
            query=request.query
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_news_summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/telex")
async def telex_handler(message: TelexMessage = Body(...)):
    """
    Telex.im integration endpoint
    Handles incoming messages from telex.im and responds appropriately
    
    Args:
        message: Telex message object
        
    Returns:
        JSON response for telex.im
    """
    try:
        user_message = message.message
        
        # Process user message to understand intent
        intent_data = process_user_message(user_message)
        
        # Fetch news based on intent
        data = await fetch_news(
            query=intent_data.get("query"),
            category=intent_data.get("category"),
            country="us",
            page_size=5 if intent_data["wants_summary"] else 10
        )
        
        articles = data.get("articles", [])
        
        if not articles:
            return JSONResponse(
                status_code=200,
                content={
                    "response": "I couldn't find any news articles. Please try a different query or category.",
                    "success": True
                }
            )
        
        # If user wants summary or message is short, provide summary
        if intent_data["wants_summary"] or len(user_message.split()) < 5:
            summary = summarize_news(articles, intent_data.get("query"))
            
            # Format response with some article links
            article_links = "\n".join([
                f"• {article.get('title', 'No title')[:80]}...\n  {article.get('url', '')}"
                for article in articles[:3]
            ])
            
            response_text = f"{summary}\n\n📰 Source Articles:\n{article_links}"
        else:
            # Return headlines
            headlines = "\n".join([
                f"{i+1}. {article.get('title', 'No title')}\n   Source: {article.get('source', {}).get('name', 'Unknown')}\n   {article.get('url', '')}\n"
                for i, article in enumerate(articles[:10])
            ])
            response_text = f"📰 Latest News Headlines:\n\n{headlines}"
        
        return JSONResponse(
            status_code=200,
            content={
                "response": response_text,
                "success": True,
                "articles_count": len(articles)
            }
        )
        
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={
                "response": f"Error: {e.detail}",
                "success": False
            }
        )
    except Exception as e:
        logger.error(f"Error in telex_handler: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "response": "Sorry, I encountered an error processing your request. Please try again.",
                "success": False,
                "error": str(e)
            }
        )


@app.get("/api/news")
async def get_news_get(
    query: Optional[str] = Query(None, description="Search query"),
    category: Optional[str] = Query(None, description="News category"),
    country: str = Query("us", description="Country code"),
    page_size: int = Query(10, description="Number of articles")
):
    """
    GET endpoint for fetching news (alternative to POST)
    """
    request = NewsRequest(
        query=query,
        category=category,
        country=country,
        page_size=page_size
    )
    return await get_news(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))

