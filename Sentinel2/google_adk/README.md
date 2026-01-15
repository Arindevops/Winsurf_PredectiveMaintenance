# Google ADK Equipment Intelligence Agent

## 🎯 Overview
Google ADK-based agent system for retrieving public web information about equipment manufacturers and models to enhance RUL predictions.

## 📁 Folder Structure
```
google_adk/
├── README.md                 # This file
├── requirements.txt          # Google ADK dependencies
├── config/
│   ├── agent_config.py      # Agent configuration
│   └── search_queries.py    # Predefined search queries
├── agents/
│   ├── __init__.py
│   ├── equipment_agent.py     # Main equipment intelligence agent
│   ├── search_agent.py      # Google search integration
│   ├── sentiment_agent.py     # Sentiment analysis
│   └── reliability_agent.py # Reliability scoring
├── utils/
│   ├── __init__.py
│   ├── web_scraper.py       # Web content extraction
│   └── data_processor.py    # Data processing utilities
└── tests/
    ├── __init__.py
    └── test_agents.py       # Agent testing
```

## 🚀 Features
- Real-time web search via Google ADK
- Manufacturer reputation analysis
- Model-specific reliability scoring
- Customer complaint analysis
- Sentiment analysis from reviews
- Enhanced RUL calculation integration

## 🔧 Integration
Integrates with existing predictive maintenance system to provide more accurate RUL predictions based on real-world performance data.
