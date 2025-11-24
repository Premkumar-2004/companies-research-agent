# voice_deep_account_plan_AUTO.py — VOICE + DEEPEST RESEARCH + AUTO-RESOLVES CONFLICTS
import os
import json
import time
import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urlunparse
from openai import OpenAI
import speech_recognition as sr
import pyttsx4

# YOUR KEY
client = OpenAI(api_key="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")

# Voice setup
r = sr.Recognizer()
mic = sr.Microphone()
engine = pyttsx4.init()
engine.setProperty('rate', 180)

def speak(text):
    print(f"AI: {text}")
    engine.say(text)
    engine.runAndWait()

def listen(prompt="Listening..."):
    speak(prompt)
    with mic as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        audio = r.listen(source, timeout=10, phrase_time_limit=10)
    try:
        text = r.recognize_google(audio).lower()
        print(f"You: {text}")
        return text
    except:
        speak("Didn't hear you. Try again.")
        return ""

def clean_url(url):
    if not url.startswith("http"): url = "https://" + url
    try: url = requests.head(url, allow_redirects=True, timeout=10).url
    except: pass
    p = urlparse(url)
    cleaned = p._replace(query="", fragment="", scheme="https")
    return urlunparse(cleaned).rstrip("/").replace("www.", "")

def scrape(url):
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        soup = BeautifulSoup(r.text, "lxml")
        for tag in soup(["script","style","nav","footer"]): tag.decompose()
        title = soup.title.string.strip() if soup.title else "Unknown"
        text = soup.get_text(separator=" ")[:30000]
        return {"title": title, "text": " ".join(text.split())}
    except: return {"title": "Unknown", "text": ""}

def get_official_url(company):
    prompt = f"Return ONLY the official homepage URL for {company}. Example: https://about.amazon.com"
    try:
        url = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": prompt}], temperature=0, max_tokens=50).choices[0].message.content.strip().strip('"\'')
        match = re.search(r'https?://[^\s<>"\']+', url)
        return match.group(0) if match else f"https://www.{company.lower().replace(' ', '')}.com"
    except: return f"https://www.{company.lower().replace(' ', '')}.com"

def deep_research(company, url, content):
    speak("Running ultra-deep research with automatic conflict resolution...")
    prompt = f"""
You are the world's best intelligence analyst.
Research {company} using Crunchbase, PitchBook, Sacra, Tracxn, LinkedIn, X, Gartner, news.

If data conflicts (e.g. funding $563M vs $863M), AUTOMATICALLY pick the most recent and credible value and put ONLY that final value in the JSON.

Website: {url}
Title: {content['title']}
Content: {content['text'][:12000]}

Return ONLY valid JSON:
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

    # Only optional correction — no forced conflict questions
    speak("Research complete. Say 'correct' if you want to change anything.")
    for key, value in data.items():
        if value:
            speak(f"{key.replace('_', ' ')}: {value}")

    if "correct" in listen("Waiting for corrections"):
        while True:
            field = listen("Which field?")
            if not field or "done" in field or "no" in field: break
            value = listen("New value")
            if value: data[field.title().replace(" ", "")] = value
            speak("Updated")

    return data

# START
speak("Voice Deep Research Agent with auto-conflict resolution is ready. Say a company or 'quit'.")

while True:
    cmd = listen("Say a company name")
    if not cmd or "quit" in cmd or "exit" in cmd:
        speak("Goodbye!")
        break

    speak(f"Researching {cmd}...")
    url = get_official_url(cmd)
    speak(f"Website: {url.split('//')[1].split('/')[0]}")
    content = scrape(url)
    data = deep_research(cmd, url, content)

    speak("Generating elite account plan...")
    plan = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": f"""
Create a killer Account Plan for {data['Company Name']} ({data.get('Description','')}).

Include:
• Strategic Importance & TAM
• Top 3 Pain Points
• Key Decision Makers
• 3 Messaging Angles
• 90-Day Sequence
• Objections & Counters
"""}]
    ).choices[0].message.content.strip()

    speak("Here is your full account plan")
    print("\n" + "="*80)
    print(f"DEEP ACCOUNT PLAN: {data.get('Company Name','').upper()}")
    print("="*80)
    for k, v in data.items():
        if v and k != "Company Name":
            print(f"{k}: {v}")
    print("\nACCOUNT PLAN:\n" + plan)
    print("="*80 + "\n")

    # Speak plan in chunks
    for chunk in [plan[i:i+500] for i in range(0, len(plan), 500)]:
        speak(chunk)

    speak("Done. Say another company or quit.")