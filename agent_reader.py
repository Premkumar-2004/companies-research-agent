# agent_reader.py — FINAL 100% WORKING VERSION (2025)
import os
from guidance import models, gen
import openai

# ←←← ADD THIS ENUM (this is what was missing!)
class ModelType:
    GPT35 = "gpt35"
    GPT4 = "gpt4"

def get_model(model_type):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in .env")
    
    if model_type == ModelType.GPT4:
        return models.OpenAI("gpt-4-turbo", api_key=api_key)
    else:
        return models.OpenAI("gpt-3.5-turbo", api_key=api_key)

def summarize(text, model):
    if not text.strip():
        return "No content found on page."
    
    lm = model
    lm += f"""Summarize this company homepage in 2–3 short sentences. Focus only on what the company does and its main product/offering.

Homepage text:
{text[:8000]}

Company summary:"""
    lm += gen(name="summary", max_tokens=300, temperature=0.3)
    return lm["summary"].strip()