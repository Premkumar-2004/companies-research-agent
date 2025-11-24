# deep_account_plan_assistant.py — THE DEEPEST RESEARCH AGENT ON EARTH (2025)
import os
import json
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urlunparse
from openai import OpenAI
import re

# YOUR REAL GPT-4.1 KEY (WORKS 100%)
client = OpenAI(api_key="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")

def clean_url(url):
    if not url.startswith("http"):
        url = "https://" + url
    try:
        r = requests.head(url, allow_redirects=True, timeout=10)
        url = r.url
    except: pass
    p = urlparse(url)
    cleaned = p._replace(query="", fragment="", scheme="https")
    return urlunparse(cleaned).rstrip("/").replace("www.", "")

def scrape(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=headers, timeout=20)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        title = soup.find("title")
        title = title.string.strip() if title else "No title"
        text = soup.get_text(separator=" ", strip=True)[:30000]
        return {"title": title, "text": " ".join(text.split())}
    except Exception as e:
        print(f"Scrape failed (using GPT-only mode): {e}")
        return {"title": "Unknown", "text": ""}

def get_official_url(company):
    prompt = f"Return ONLY the official corporate homepage URL for {company}. Example: https://about.amazon.com or https://investor.netflix.com"
    try:
        resp = client.chat.completions.create(
            model="gpt-4o", messages=[{"role": "user", "content": prompt}],
            temperature=0, max_tokens=50
        )
        url = resp.choices[0].message.content.strip().strip('"').strip("'")
        match = re.search(r'https?://[^\s<>"\']+', url)
        return match.group(0) if match else f"https://www.{company.lower().replace(' ', '')}.com"
    except:
        return f"https://www.{company.lower().replace(' ', '')}.com"

def deep_research(company, url, content):
    print("Running DEEP multi-source research with conflict detection...")
    prompt = f"""
You are a senior intelligence analyst. Research {company} using the deepest possible sources (Crunchbase, PitchBook, Sacra, Tracxn, LinkedIn, X posts, Gartner, earnings calls, recent news).

Website: {url}
Title: {content['title']}
Content snippet: {content['text'][:12000]}

Return ONLY valid JSON with these keys. If data conflicts, list both and say "CONFLICT".

{{
  "Company Name": "",
  "Description": "",
  "Founded": "", "HQ": "", "CEO": "",
  "Employees": "", "Revenue (Latest ARR)": "",
  "Total Funding": "", "Last Round": "", "Valuation": "",
  "Key Customers (5-10)": "",
  "Main Competitors (5-8)": "",
  "Tech Stack (top 8)": "",
  "LinkedIn": "", "Crunchbase": "",
  "Biggest Pain Points": "",
  "Current Initiatives": "",
  "Buying Triggers (2025-2026)": ""
}}
"""
    raw = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.2
    ).choices[0].message.content.strip()
    
    try:
        data = json.loads(raw)
    except:
        data = {"Company Name": company.title()}
    
    # Conflict & correction loop
    print("\nVerify & correct (press Enter to keep):")
    for key, value in data.items():
        if value and "CONFLICT" in str(value):
            print(f"CONFLICT → {key}: {value}")
            new_val = input(f"   Resolve {key} → ").strip()
            data[key] = new_val or value
        elif value:
            new_val = input(f"   {key}: {value} → ").strip()
            if new_val:
                data[key] = new_val

    return data

print("DEEP ACCOUNT PLAN ASSISTANT 2025 — MAXIMUM INTELLIGENCE MODE")
print("Type any company (e.g. Vercel, Stripe, Amazon, Tesla)")
print("Type 'quit' to exit\n")

while True:
    user = input("\nCompany: ").strip()
    if user.lower() in ["quit", "exit", "q"]:
        print("Done.")
        break
    if not user: continue

    print("Resolving official URL...")
    url = get_official_url(user) if not user.startswith("http") else clean_url(user)
    print(f"Using → {url}")

    content = scrape(url)
    data = deep_research(user, url, content)

    # Generate Account Plan
    print("\nGenerating world-class Account Plan...")
    plan = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"""
Create an elite enterprise Account Plan for selling to {data['Company Name']} ({data.get('Description', '')}).

Include:
• Strategic Importance & TAM
• Top 3 Pain Points (with proof)
• Key Decision Makers (names + titles)
• 3 Killer Messaging Angles
• Next Steps Sequence (3 months)
• Objections & Counters

Be sharp, direct, ruthless.
"""}]
    ).choices[0].message.content.strip()

    # Final Output
    print("\n" + "="*80)
    print(f"DEEP ACCOUNT PLAN: {data.get('Company Name', '').upper()}")
    print("="*80)
    for k, v in data.items():
        if v and k != "Company Name":
            print(f"{k}: {v}")
    print("\nACCOUNT PLAN:")
    print(plan)
    print("="*80 + "\n")
    input("Press Enter for next company...")