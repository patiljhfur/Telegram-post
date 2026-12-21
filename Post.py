import os, json, html, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
  "https://news.google.com/rss/search?q=sarkari+naukri+vacancy+when:1d&hl=en-IN&gl=IN&ceid=IN:en",
  "https://news.google.com/rss/search?q=nagpur+jobs+vacancy+when:1d&hl=en-IN&gl=IN&ceid=IN:en",
]
MAX_POSTS = 5
HOURS = 24

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

def send(text):
  data = json.dumps({
    "chat_id": CHAT_ID,
    "text": text,
    "parse_mode": "HTML",
    "disable_web_page_preview": True
  }).encode()
  req = urllib.request.Request(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
    data=data, headers={"Content-Type": "application/json"})
  try:
    urllib.request.urlopen(req)
    print("sent ok")
  except urllib.error.HTTPError as e:
    print("TELEGRAM ERROR:", e.code, e.read().decode())
    raise SystemExit(1)

cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS)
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
  t = html.escape(title)
  l = html.escape(link, quote=True)
  send(f'🆕 <b>Latest Job Update</b>\n\n{t}\n\n👉 <a href="{l}">Details yahan dekho</a>')

if not jobs:
  print("No new jobs found")
