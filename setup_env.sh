#!/bin/bash
# Bash script to create .env file from .env.example
# This script helps you set up your environment variables

echo "Creating .env file from .env.example..."

if [ -f .env.example ]; then
    cp .env.example .env
    echo ".env file created successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Open the .env file in a text editor"
    echo "2. Replace 'your_news_api_key_here' with your actual NewsAPI key"
    echo "3. Replace 'your_gemini_api_key_here' with your actual Gemini API key"
    echo "4. Save the file"
    echo ""
    echo "Get your API keys:"
    echo "- NewsAPI: https://newsapi.org/register"
    echo "- Gemini: https://makersuite.google.com/app/apikey"
else
    echo "Error: .env.example file not found!"
    echo "Creating .env file with template..."
    
    cat > .env << EOF
# News API Key (Get from https://newsapi.org/)
# Replace 'your_news_api_key_here' with your actual API key
NEWS_API_KEY=your_news_api_key_here

# Google Gemini API Key (Get from https://makersuite.google.com/app/apikey)
# Replace 'your_gemini_api_key_here' with your actual API key
GEMINI_API_KEY=your_gemini_api_key_here

# Port (default: 8000, Railway will set this automatically)
PORT=8000
EOF
    
    echo ".env file created!"
fi


