# AI News Agent

An intelligent AI agent that fetches latest news headlines and provides AI-powered summaries using Google Gemini. Built with FastAPI and designed for integration with telex.im messaging platform.

## Features

- 📰 **Fetch Latest News**: Get the latest news headlines from multiple categories (technology, business, sports, health, science, entertainment)
- 🤖 **AI Summarization**: Uses Google Gemini to generate intelligent summaries of news articles
- 🔍 **Smart Query Processing**: Understands user intent and extracts queries from natural language
- 🌐 **Telex.im Integration**: Ready-to-use JSON workflow for telex.im platform
- 🚀 **Railway Ready**: Pre-configured for easy deployment on Railway
- ✅ **Error Handling**: Robust error handling and validation
- 📊 **Health Checks**: Built-in health check endpoints

## Tech Stack

- **Framework**: FastAPI
- **LLM**: Google Gemini Pro
- **News API**: NewsAPI.org
- **Deployment**: Railway
- **Integration**: Telex.im

## Prerequisites

1. **NewsAPI Key**: Get a free API key from [NewsAPI.org](https://newsapi.org/)
2. **Google Gemini API Key**: Get an API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
3. **Python 3.9+**: Ensure you have Python 3.9 or higher installed

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd test-agent
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   # Copy the example file
   cp .env.example .env
   # Windows: copy .env.example .env
   
   # Edit .env file and add your actual API keys:
   # NEWS_API_KEY=your_actual_news_api_key
   # GEMINI_API_KEY=your_actual_gemini_api_key
   ```
   
   The application will automatically load variables from the `.env` file using `python-dotenv`.

5. **Run the application**:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### Health Check
```
GET /health
```
Returns the health status of the service.

### Get News
```
POST /api/news
GET /api/news?query=technology&category=tech&page_size=10
```
Fetches latest news headlines.

**Request Body (POST)**:
```json
{
  "query": "artificial intelligence",
  "category": "technology",
  "country": "us",
  "page_size": 10
}
```

### Get News Summary
```
POST /api/news/summary
```
Fetches and summarizes news articles.

**Request Body**:
```json
{
  "query": "technology",
  "category": "technology",
  "country": "us",
  "page_size": 5
}
```

### Telex.im Endpoint
```
POST /api/telex
```
Handles incoming messages from telex.im platform.

**Request Body**:
```json
{
  "message": "get me latest tech news summary",
  "user_id": "user123",
  "chat_id": "chat456"
}
```

## Telex.im Integration

1. **Deploy your application** to Railway (see Deployment section)

2. **Update the webhook URL** in `telex_workflow.json`:
   ```json
   "webhook": {
     "url": "https://YOUR_APP_NAME.railway.app/api/telex",
     ...
   }
   ```

3. **Import the workflow** in telex.im:
   - Go to your telex.im dashboard
   - Navigate to Workflows
   - Click "Import Workflow"
   - Paste the contents of `telex_workflow.json`
   - Update the webhook URL with your Railway deployment URL

4. **Test the integration**:
   - Send a message containing "news" to your telex.im chat
   - Or use commands: `/news` or `/summary`

## Usage Examples

### Example 1: Get Latest Tech News
```bash
curl -X POST "http://localhost:8000/api/telex" \
  -H "Content-Type: application/json" \
  -d '{"message": "get me latest technology news"}'
```

### Example 2: Get News Summary
```bash
curl -X POST "http://localhost:8000/api/telex" \
  -H "Content-Type: application/json" \
  -d '{"message": "summarize latest business news"}'
```

### Example 3: Search Specific Topic
```bash
curl -X POST "http://localhost:8000/api/telex" \
  -H "Content-Type: application/json" \
  -d '{"message": "news about artificial intelligence"}'
```

### Example 4: Direct API Call
```bash
curl -X POST "http://localhost:8000/api/news/summary" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "technology",
    "category": "technology",
    "page_size": 5
  }'
```

## Deployment on Railway

### Step 1: Prepare for Deployment

1. **Push your code** to a Git repository (GitHub, GitLab, etc.)

2. **Create a Railway account** at [railway.app](https://railway.app)

### Step 2: Deploy on Railway

1. **Create a new project** in Railway
2. **Connect your Git repository**
3. **Add environment variables**:
   - `NEWS_API_KEY`: Your NewsAPI key
   - `GEMINI_API_KEY`: Your Google Gemini API key
   - `PORT`: Railway sets this automatically, but you can override if needed

4. **Deploy**: Railway will automatically detect the Python app and deploy it

### Step 3: Get Your Deployment URL

1. After deployment, Railway will provide a URL like: `https://your-app-name.railway.app`
2. Update the webhook URL in `telex_workflow.json` with this URL

### Step 4: Test Your Deployment

```bash
curl https://your-app-name.railway.app/health
```

## Project Structure

```
test-agent/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── telex_workflow.json     # Telex.im workflow configuration
├── railway.json            # Railway deployment configuration
├── .env.example            # Environment variables template
└── README.md               # Documentation
```

## Configuration

### Environment Variables

Create a `.env` file in the project root (copy from `.env.example`) with the following variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `NEWS_API_KEY` | NewsAPI.org API key | Yes |
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `GEMINI_MODEL` | Gemini model name (default: `gemini-1.5-flash`) | No |
| `PORT` | Server port (default: 8000) | No |

**Gemini Model Options:**
- `gemini-1.5-flash` (default) - Fast and cost-effective, recommended for most use cases
- `gemini-1.5-pro` - Better quality, slower and more expensive

**Note**: The `.env` file is automatically loaded by the application. Never commit the `.env` file to Git (it's already in `.gitignore`).

### News Categories

Available categories:
- `business`
- `entertainment`
- `general`
- `health`
- `science`
- `sports`
- `technology`

### Country Codes

Use ISO 3166-1 alpha-2 country codes (e.g., `us`, `gb`, `ca`, `au`)

## Error Handling

The API includes comprehensive error handling:
- **400 Bad Request**: Invalid request parameters
- **500 Internal Server Error**: Server-side errors (missing API keys, API failures, etc.)
- **503 Service Unavailable**: External API failures

All errors return JSON responses with descriptive error messages.

## Testing

### Local Testing

```bash
# Start the server
uvicorn main:app --reload

# Test health endpoint
curl http://localhost:8000/health

# Test news endpoint
curl -X POST http://localhost:8000/api/news \
  -H "Content-Type: application/json" \
  -d '{"category": "technology", "page_size": 5}'

# Test summary endpoint
curl -X POST http://localhost:8000/api/news/summary \
  -H "Content-Type: application/json" \
  -d '{"category": "technology", "page_size": 5}'

# Test telex endpoint
curl -X POST http://localhost:8000/api/telex \
  -H "Content-Type: application/json" \
  -d '{"message": "get me latest tech news summary"}'
```

## API Response Format

### Success Response
```json
{
  "response": "Summary text here...",
  "success": true,
  "articles_count": 5
}
```

### Error Response
```json
{
  "response": "Error message here",
  "success": false,
  "error": "Detailed error information"
}
```

## Limitations

1. **NewsAPI Free Tier**: Limited to 100 requests per day
2. **Gemini API**: Rate limits apply based on your Google Cloud quota
3. **Article Limit**: Summaries are limited to 10 articles for performance

## Troubleshooting

### Issue: "News API key not configured"
**Solution**: Make sure `NEWS_API_KEY` is set in your environment variables.

### Issue: "Gemini API key not configured"
**Solution**: Make sure `GEMINI_API_KEY` is set in your environment variables.

### Issue: "Failed to fetch news"
**Solution**: 
- Check your NewsAPI key is valid
- Verify you haven't exceeded rate limits
- Check your internet connection

### Issue: "Error generating summary"
**Solution**:
- Check your Gemini API key is valid
- Verify you have sufficient quota
- Check the API status

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the Troubleshooting section
2. Review the API documentation
3. Open an issue on GitHub

## Demo

Once deployed, you can test the API at:
- Health: `https://your-app-name.railway.app/health`
- API Docs: `https://your-app-name.railway.app/docs` (FastAPI auto-generated docs)

## Future Enhancements

- [ ] Add caching for news articles
- [ ] Support for multiple languages
- [ ] Custom news sources
- [ ] WebSocket support for real-time updates
- [ ] User preferences and favorites
- [ ] News sentiment analysis

