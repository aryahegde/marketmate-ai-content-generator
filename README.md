# MarketMate — AI Content Generator for MSMEs

MarketMate is a simple AI-powered tool for small businesses (MSMEs) that generates:

- LinkedIn posts  
- Instagram captions  
- Customer email drafts  

All content is generated using a Large Language Model (LLM), with adjustable tone and creativity.

---

## How to Run

Clone the repo, install dependencies, set your OpenAI API key, and run the app in one go:

```bash
git clone https://github.com/aryahegde/marketmate-ai-content-generator.git
cd marketmate-ai-content-generator
pipenv install
echo "OPENAI_API_KEY=your_api_key_here" > .env
pipenv run streamlit run app.py
```

Open your browser at the URL Streamlit provides (usually http://localhost:8501) to start generating content.




