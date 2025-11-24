# utils.py — 2025 working version (no requests-html needed)
from urllib.parse import urlparse, urlunparse
import requests

def remove_www(url):
    parsed_url = urlparse(url)
    netloc = parsed_url.netloc.replace("www.", "")
    return urlunparse((parsed_url.scheme, netloc, parsed_url.path,
                       parsed_url.params, parsed_url.query, parsed_url.fragment))

def get_final_url(url):
    """Follow redirects and return the final URL after all redirects"""
    try:
        response = requests.head(url, allow_redirects=True, timeout=10)
        return response.url
    except Exception as e:
        print(f"Redirect error on {url}: {e}")
        try:
            response = requests.get(url, allow_redirects=True, timeout=15)
            return response.url
        except:
            return url  # fallback

def clean_url(url):
    print(f"Cleaning {url}")
    try:
        # Step 1: Follow redirects to get final URL
        final_url = get_final_url(url)
        if not final_url:
            return None

        # Step 2: Parse and clean
        parsed = urlparse(final_url)
        
        # Remove query parameters (UTM tags, etc.)
        cleaned = parsed._replace(query="", fragment="")
        
        # Force https
        if not cleaned.scheme:
            cleaned = cleaned._replace(scheme="https")
        elif cleaned.scheme != "https":
            cleaned = cleaned._replace(scheme="https")

        clean_str = urlunparse(cleaned)
        
        # Fix triple slashes, remove www, trailing slash
        clean_str = clean_str.replace("///", "//").replace("http://", "https://")
        clean_str = remove_www(clean_str)
        if clean_str.endswith("/"):
            clean_str = clean_str[:-1]

        print(f"Cleaned → {clean_str}")
        return clean_str

    except Exception as e:
        print(f"Failed to clean {url}: {e}")
        return None