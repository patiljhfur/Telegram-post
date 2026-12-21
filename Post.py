import os, json, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
  "https://news.google.com/rss/search?q=sarkari+naukri+vacancy+when:7d&hl=en-IN&gl=IN&ceid=IN:en",
  "https://news.google.com/rss/search?q=government+job+recruitment+india+when:7d&hl=en-IN&gl=IN&ceid=IN:en",
  "https://news.google.com/rss/search?q=railway+bank+ssc+upsc+recruitment+when:7d&hl=en-IN&gl=IN&ceid=IN:en",
  "https://news.google.com/rss/search?q=bharti+notification+when:7d&hl=hi&gl=IN&ceid=IN:hi",
]
MAX_POSTS = 5

def send(text):
  data = json.dumps({"chat_id": os.environ["CHAT_ID"], "text": text, "disable_web_page_preview": False}).encode()
  req = urllib.request.Request(
    f"https://api.telegram.org/bot{os.environ['BOT_TOKEN']}/sendMessage",
    data=data, headers={"Content-Type": "application/json"})
  urllib.request.urlopen(req)

cutoff = datetime.now(timezone.utc) - timedelta(hours=168)
seen, jobs = set(), []

for url in FEEDS:
  try:
    root = ET.fromstring(urllib.request.urlopen(url, timeout=30).read())
  except Exception as e:
    print("feed error:", e)
    continue
  for item in root.iter("item"):
    title = (item.findtext("title") or "").strip()
    link = (item.findtext("link") or "").strip()
    pub = item.findtext("pubDate")
    if not title or title in seen:
      continue
    try:
      if pub and parsedate_to_datetime(pub) < cutoff:
        continue
    except Exception:
      pass
    seen.add(title)
    jobs.append((title, link))

for title, link in jobs[:MAX_POSTS]:
  send(f"🆕 Latest Job Update\n\n{title}\n\n🔗 Details: {link}")

if not jobs:
  print("No new jobs today")
