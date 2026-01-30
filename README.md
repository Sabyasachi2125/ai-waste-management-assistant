# 🌱 AI Waste Management & Recycling Assistant

An intelligent, gamified system for sustainable waste management that helps users properly sort, recycle, and dispose of household waste while earning rewards for eco-friendly actions.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Contributions Welcome](https://img.shields.io/badge/Contributions-Welcome-brightgreen)](CONTRIBUTING.md)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](#)

## 📸 Screenshots

<div align="center">
  <img src="screenshots/main-interface.png" alt="Main Interface" width="45%">
  <img src="screenshots/chat-conversation.png" alt="Chat Conversation" width="45%">
</div>

<div align="center">
  <img src="screenshots/analysis-results.png" alt="Analysis Results" width="45%">
  <img src="screenshots/detailed-modal.png" alt="Detailed Analysis" width="45%">
</div>

<div align="center">
  <img src="screenshots/leaderboard.png" alt="Leaderboard" width="45%">
</div>

## 🎯 Features

### Core Functionality
- **Smart Waste Classification**: AI-powered identification of waste types (organic, plastic, paper, metal, glass, electronic, hazardous)
- **Bin Recommendation**: Tells you exactly which bin to use for each item
- **Recyclability Status**: Clear indication of whether items can be recycled
- **Environmental Education**: Detailed explanations of environmental impact
- **Practical Tips**: Actionable advice for proper disposal and preparation

### Gamification System
- **Reward Points**: Earn points for sustainable actions (+10 for recycling, +8 for composting, +15 for hazardous handling)
- **Progress Tracking**: Monitor your sustainability journey with streaks and achievements
- **Leaderboard**: Compete with others in your community
- **Educational Scoring**: Even learning about proper disposal earns points

### Technical Excellence
- **CPU-Only Operation**: Runs efficiently on standard hardware
- **Local Deployment**: No cloud dependencies required
- **RAG Integration**: Knowledge retrieval using FAISS vector database
- **Mock LLM Fallback**: Intelligent responses without external API dependencies
- **Responsive UI**: Modern chat-style interface with real-time feedback

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Frontend      │    │   FastAPI        │    │   AI Components  │
│   (HTML/CSS/JS) │◄──►│   Backend        │◄──►│   (Agent/RAG)    │
└─────────────────┘    └──────────────────┘    └──────────────────┘
                              │                         │
                              ▼                         ▼
                    ┌──────────────────┐    ┌──────────────────┐
                    │   Scoring System │    │   Knowledge Base │
                    │   (Gamification) │    │   (Text Files)   │
                    └──────────────────┘    └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (tested) or compatible OS
- 4GB RAM minimum (8GB recommended)
- Internet connection for initial setup

### Installation Steps

1. **Clone and Navigate**
```bash
cd "c:\Users\SABYASACHI\AI waste management & recycling assistant"
```

2. **Create Virtual Environment**
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Environment (Optional)**
```bash
copy .env.example .env
# Edit .env to add IBM Watsonx credentials if desired
```

5. **Run the Backend Server**
```bash
cd backend
python main.py
```

6. **Open the Frontend**
- Open `frontend/index.html` in your web browser
- Or serve it with a local server:
```bash
# From frontend directory
python -m http.server 3000
```

### First Use
1. Navigate to `http://localhost:8000/docs` to see API documentation
2. Open the frontend interface
3. Try sample inputs:
   - "plastic bottle"
   - "banana peel" 
   - "lithium battery"
   - "newspaper"

## 📁 Project Structure

```
AI waste management & recycling assistant/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── agent.py             # Agentic AI reasoning
│   ├── rag.py               # FAISS-based RAG system
│   ├── granite_interface.py # IBM Granite LLM interface
│   └── scoring.py           # Gamification system
├── data/
│   ├── recycling_rules.txt   # Municipal recycling guidelines
│   ├── waste_categories.txt  # Waste classification system
│   └── environmental_impact.txt # Environmental data
├── frontend/
│   ├── index.html           # Main interface
│   ├── style.css            # Styling
│   └── script.js            # Client-side logic
├── requirements.txt          # Python dependencies
├── .env.example             # Environment configuration template
└── README.md                # This file
```

## 🔧 API Endpoints

### POST `/analyze-waste`
Analyze waste item and provide comprehensive guidance

**Request:**
```json
{
  "waste_description": "plastic water bottle",
  "location": "urban",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "waste_item": "plastic water bottle",
  "category": "Plastic",
  "recyclable": true,
  "bin_type": "Dry/Recyclable",
  "explanation": "Plastic bottles should be rinsed clean...",
  "tips": ["Rinse before recycling", "Remove cap"],
  "environmental_impact": "Recycling plastic bottles...",
  "points": {
    "points_earned": 10,
    "total_score": 50,
    "current_streak": 3
  },
  "confidence": 0.92
}
```

### GET `/leaderboard`
Retrieve top users by sustainability points

### GET `/user-stats/{user_id}`
Get detailed statistics for specific user

### GET `/health`
System health check endpoint

## 🎮 Gamification System

### Point Values
- **Recycling**: +10 points
- **Composting**: +8 points  
- **Hazardous Waste Handling**: +15 points
- **Education/Learning**: +2 points
- **Proper Sorting**: +5 points

### Multipliers
- **Difficult Items**: 1.3x (electronics, chemicals)
- **Learning from Mistakes**: 1.5x
- **Consistent Behavior**: Up to 1.2x (streak bonuses)

### Achievements
- Eco Champion (1000+ points)
- Green Warrior (500+ points)
- Perfect Month (30 day streak)
- Weekly Winner (7 day streak)

## 🧠 AI Components

### Agentic Reasoning
The system uses multi-step reasoning:
1. **Classification**: Identify waste type using pattern matching
2. **Retrieval**: Fetch relevant rules using RAG
3. **Generation**: Create explanation using LLM
4. **Scoring**: Award appropriate points
5. **Response**: Format comprehensive guidance

### RAG System
- **FAISS Vector Database**: Efficient similarity search
- **Sentence Transformers**: Semantic embeddings
- **Knowledge Base**: Curated recycling information
- **Context Retrieval**: Relevant rules for each query

### LLM Integration
- **Primary**: IBM Granite via Watsonx (configurable)
- **Fallback**: Intelligent mock responses
- **Context-Aware**: Responses enhanced with retrieved information

## 🛠️ Customization

### Adding New Waste Categories
1. Update `data/waste_categories.txt`
2. Add patterns in `agent.py` `_build_classification_patterns()`
3. Update scoring rules in `scoring.py`

### Modifying Point System
Edit `scoring.py`:
```python
self.base_points = {
    ActionCategory.RECYCLING: 15,  # Changed from 10
    # ... other categories
}
```

### Extending Knowledge Base
Add new `.txt` files in `data/` directory and update `rag.py` to include them.

## 🧪 Testing

### Backend Tests
```bash
cd backend
python -m pytest
```

### Manual Testing
1. Start backend server
2. Open frontend interface
3. Test various waste items:
   - Common recyclables: "plastic bottle", "newspaper"
   - Organic waste: "apple core", "coffee grounds"
   - Hazardous items: "battery", "paint thinner"
   - Edge cases: "pizza box", "mixed materials"

## 📊 Performance Metrics

### System Requirements
- **CPU**: Intel i5 or equivalent
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB free space
- **Startup Time**: ~30 seconds (first run downloads models)

### Response Times
- **Simple Queries**: 1-2 seconds
- **Complex Analysis**: 2-4 seconds
- **First Request**: 5-10 seconds (model loading)

## 🔒 Privacy & Security

- **Local Processing**: All data processed on your machine
- **No Data Collection**: User data not stored or transmitted
- **Environment Isolation**: API keys stored locally only
- **CORS Protection**: Configurable origin restrictions

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **UN SDGs**: Aligns with Sustainable Development Goals 11 & 12
- **Sentence Transformers**: For embedding generation
- **FAISS**: For efficient similarity search
- **FastAPI**: For robust API framework
- **IBM Granite**: For advanced language understanding

## 🆘 Troubleshooting

### Common Issues

**Issue**: "Module not found" errors
**Solution**: Ensure virtual environment is activated and requirements installed

**Issue**: Slow first response
**Solution**: Initial model loading takes time, subsequent requests are faster

**Issue**: API connection refused
**Solution**: Check that backend server is running on port 8000

**Issue**: Blank frontend
**Solution**: Verify browser console for JavaScript errors

### Getting Help
- Check browser developer console for frontend errors
- Review backend logs for API issues
- Ensure all dependencies are properly installed
- Verify Python version compatibility

## 🌟 Future Enhancements

- [ ] Mobile app version
- [ ] Barcode scanning integration
- [ ] Local recycling center database
- [ ] Multi-language support
- [ ] Advanced image recognition
- [ ] Community features and challenges
- [ ] Carbon footprint tracking
- [ ] Integration with smart bins

---

<p align="center">
  Made with ❤️ for a sustainable future<br>
  Let's make waste management smart and rewarding!
</p>