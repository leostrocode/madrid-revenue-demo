import json, urllib.request, datetime, pathlib
from zoneinfo import ZoneInfo
url="https://datos.madrid.es/dataset/300107-0-agenda-actividades-eventos/resource/300107-5-agenda-actividades-eventos-json/download/300107-5-agenda-actividades-eventos-json.json"
now=datetime.datetime.now(ZoneInfo("Europe/Madrid"))
req=urllib.request.Request(url,headers={"User-Agent":"MadridRevenueDemo/2.0"})
with urllib.request.urlopen(req,timeout=60) as response:
    raw=json.load(response)
rows=raw.get("@graph") if isinstance(raw,dict) else raw
if not isinstance(rows,list): raise ValueError("Unexpected municipal feed schema")
events=[]
for row in rows:
    title=row.get("title")
    start=str(row.get("dtstart",""))[:10]
    end=str(row.get("dtend",start))[:10]
    try:
        a=datetime.date.fromisoformat(start); b=datetime.date.fromisoformat(end)
    except ValueError: continue
    if not title or b<now.date() or a>now.date()+datetime.timedelta(days=365): continue
    events.append({"title":str(title),"start":start,"end":end,"source":"Ayuntamiento de Madrid","url":row.get("link","")})
if not events: raise ValueError("No valid future events; preserve previous snapshot")
pathlib.Path("events.json").write_text(json.dumps({"updated":now.isoformat(),"source":url,"events":events},ensure_ascii=False),encoding="utf-8")
