# research_agent_2025.py — FINAL FINAL VERSION
import os, time, requests, json
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urlunparse
from dotenv import load_dotenv
from pyairtable import Api
from openai import OpenAI

load_dotenv()

# NEW 2025 METHOD — uses PAT correctly
api = Api(os.getenv("AIRTABLE_PAT"))
table = api.table(os.getenv("BASE_ID"), "Automagic")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def clean_url(url):
    try:
        r = requests.head(url, allow_redirects=True, timeout=10)
        url = r.url
    except: pass
    p = urlparse(url)
    cleaned = p._replace(query="", fragment="")
    cleaned = cleaned._replace(scheme="https")
    final = urlunparse(cleaned).rstrip("/").replace("www.", "")
    return final

def scrape(url):
    try:
        r = requests.get(url, headers={"User-Agent": "ResearchBot"}, timeout=15)
        soup = BeautifulSoup(r.text, "lxml")
        for x in soup(["script","style","nav","footer"]): x.decompose()
        title = soup.title.string.strip() if soup.title else ""
        text = " ".join(p.get_text() for p in soup.find_all("p"))
        return {"title": title, "text": " ".join(text.split())[:12000]}
    except: return {"title": "", "text": ""}

print("Starting research agent...")

# TEST CONNECTION FIRST
try:
    test = table.all(max_records=1)
    print("Airtable connection OK —", len(test), "records visible")
except Exception as e:
    print("AIRTABLE STILL NOT WORKING:", e)
    exit()

# STEP 1
records = table.all(formula="{Status} = 'New'", max_records=10)
print(f"Found {len(records)} companies to process")

for r in records:
    url = r['fields'].get('URL')
    clean = clean_url(url)
    print(f"→ {clean}")
    page = scrape(clean)
    
    resp = client.chat.completions.create(
        model="gpt-4.1",
        messages=[{"role": "system", "content": "Summarize the company in 2-3 sentences."},
                  {"role": "user", "content": page['text'][:10000]}],
        temperature=0.2
    )
    summary = resp.choices[0].message.content.strip()

    table.update(r['id'], {
        "URL": clean,
        "Page title": page['title'],
        "Page summary": summary,
        "Status": "Read"
    })
    print("DONE")
    time.sleep(1)

print("FINISHED — check your Airtable!")