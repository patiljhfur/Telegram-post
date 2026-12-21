import os, json, html, re, urllib.request, urllib.error
from datetime import datetime, timedelta

KEY = os.environ["JOOBLE_KEY"].strip()
BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

# (keywords, city). Har search = 1 API request
SEARCHES = [("fresher", "Nagpur")]
MAX_POSTS = 5
DAYS = 2

QUALS = ["10th", "12th", "ITI", "Diploma", "Graduate", "Graduation",
         "B.Tech", "B.E", "B.Com", "B.Sc", "BBA", "BCA", "MBA", "MCA",
         "M.Tech", "M.Sc", "Post Graduate"]

def clean(s):
  s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
  return re.sub(r"\s+", " ", s).strip()

def fetch(what, where):
  body = json.dumps({"keywords": what, "location": where, "page": "1"}).encode()
  req = urllib.request.Request(
    f"https://jooble.org/api/{KEY}", data=body,
    headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
  return json.loads(urllib.request.urlopen(req, timeout=30).read()).get("jobs", [])

def fresh(j):
  try:
    d = datetime.strptime(j.get("updated", "")[:10], "%Y-%m-%d")
    return d >= datetime.utcnow() - timedelta(days=DAYS)
  except Exception:
    return True

def qualification(text):
  found = [q for q in QUALS if re.search(r"\b" + re.escape(q) + r"\b", text, re.I)]
  return ", ".join(found[:3]) if found else "Not mentioned"

def send(text):
  data = json.dumps({"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML",
                     "disable_web_page_preview": True}).encode()
  req = urllib.request.Request(
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
    data=data, headers={"Content-Type": "application/json"})
  try:
    urllib.request.urlopen(req)
    print("sent ok")
  except urllib.error.HTTPError as e:
    print("TELEGRAM ERROR:", e.code, e.read().decode())
    raise SystemExit(1)

seen, jobs = set(), []
for what, where in SEARCHES:
  try:
    for j in fetch(what, where):
      key = j.get("id") or j.get("link")
      if key in seen or not fresh(j):
        continue
      seen.add(key)
      jobs.append(j)
  except Exception as e:
    print("jooble error:", e)

esc = lambda s: html.escape(str(s or "").strip())

for j in jobs[:MAX_POSTS]:
  desc = clean(j.get("snippet"))
  role = desc[:160] + ("..." if len(desc) > 160 else "")
  text = (
    "🆕 <b>Job Alert</b>\n\n"
    f"💼 <b>Post:</b> {esc(clean(j.get('title')))}\n"
    f"🏢 <b>Company:</b> {esc(j.get('company')) or 'Not mentioned'}\n"
    f"📍 <b>City:</b> {esc(j.get('location')) or 'Not mentioned'}\n"
    f"🎓 <b>Qualification:</b> {esc(qualification(desc))}\n"
    f"💰 <b>CTC:</b> {esc(j.get('salary')) or 'Not mentioned'}\n"
    f"🛠 <b>Role:</b> {esc(role)}\n\n"
    f'👉 <a href="{html.escape(j.get("link", ""), quote=True)}">Apply yahan karo</a>'
  )
  send(text)

if not jobs:
  print("No new jobs found")
