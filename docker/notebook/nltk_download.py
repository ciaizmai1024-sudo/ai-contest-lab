"""Pre-fetch NLTK resources into the image so the platform never downloads at runtime."""
import nltk

DIR = "/usr/local/share/nltk_data"
for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]:
    ok = nltk.download(pkg, download_dir=DIR, quiet=True)
    if not ok:
        raise SystemExit(f"NLTK resource download failed: {pkg}")
print("NLTK resources ready in", DIR)
