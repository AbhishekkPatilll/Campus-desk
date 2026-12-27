"""Fetch the public source document (the only step that needs the internet)."""
import sys
import requests
from rag import PDF

URL = "https://nmamit.nitte.edu.in/syllabus/ndu/2022-26/B.Tech_AI&DS_Regulations_2022.pdf"
MANUAL = f"Download it in your browser and save it as data/syllabus.pdf:\n{URL}"

try:
    r = requests.get(URL, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    if not r.content.startswith(b"%PDF"):
        sys.exit("The server did not return a PDF. " + MANUAL)
    PDF.parent.mkdir(exist_ok=True)
    PDF.write_bytes(r.content)
    print("Saved", PDF)
except requests.RequestException as e:
    sys.exit(f"Download failed ({e}). " + MANUAL)
