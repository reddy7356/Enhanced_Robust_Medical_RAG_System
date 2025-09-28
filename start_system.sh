#!/bin/bash
# Enhanced Medical RAG System Startup Script

echo "🏥 Enhanced Medical RAG System - 1000 Cases"
echo "=========================================="

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please run setup first."
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if OpenAI API key is set
if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
    echo "⚠️  Please set your OpenAI API key in the .env file"
    exit 1
fi

echo "✅ Environment configured"

# Ask user what to do
echo ""
echo "What would you like to do?"
echo "1. Integrate 1000 cases and start system"
echo "2. Launch web interface only"
echo "3. Process medical terminology"
echo "4. Run system test"

read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo "🔄 Integrating 1000 cases..."
        python integrate_1000_cases.py
        ;;
    2)
        echo "🌐 Launching web interface..."
        python enhanced_medical_web_interface.py
        ;;
    3)
        echo "📄 Processing medical terminology..."
        python process_medical_terminology.py
        ;;
    4)
        echo "🧪 Running system test..."
        python enhanced_medical_rag_system.py
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac
