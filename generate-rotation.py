#!/usr/bin/env python3
"""Compile reviewed clips into the app's existing, date-addressable v1 schedule."""
import argparse, datetime as dt, hashlib, json, re
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
FIELDS = ("title", "reference", "verse", "reflection", "prayer", "question", "video")
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def date(value): return dt.date.fromisoformat(value)
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start",type=date,default=dt.datetime.now(ZoneInfo("America/Chicago")).date()+dt.timedelta(days=2))
    p.add_argument("--through",type=date,required=True)
    p.add_argument("--inventory",type=Path,help="Optional verified Git tree inventory for tests without video bytes.")
    args=p.parse_args()
    if args.through<args.start: p.error("--through must not precede --start")
    catalog=load(ROOT/"rotation-catalog.json")
    schedule=load(ROOT/"daily-content.json")
    if catalog["schemaVersion"]!=1 or schedule["schemaVersion"]!=1: raise ValueError("Unsupported schema")
    inventory={x["path"]:x["sha"] for x in load(args.inventory)} if args.inventory else None
    fingerprints={}
    def verify_video(path):
        if not re.fullmatch(r"videos/[A-Za-z0-9._-]+\.mp4",path): raise ValueError("Invalid video path: "+path)
        if inventory is not None: return inventory[path]
        if path not in fingerprints: fingerprints[path]=digest(ROOT/path)
        return fingerprints[path]
    def validate(clip):
        for k in FIELDS:
            if not isinstance(clip.get(k),str) or not clip[k].strip(): raise ValueError("Missing "+k)
        return verify_video(clip["video"])
    clips=catalog["clips"]
    ids=[validate(c) for c in clips]
    if len(ids)!=len(set(ids)): raise ValueError("Duplicate video bytes in rotation catalog")
    if not clips: raise ValueError("Empty rotation catalog")
    prior={}
    for entry in schedule["devotionals"]:
        validate(entry)
        d=date(entry["date"])
        if d in prior: raise ValueError("Duplicate schedule date "+str(d))
        prior[d]=entry
    if prior and max(prior)>args.through: raise ValueError("--through would shorten the existing schedule")
    fixed={date(x["date"]):x for x in catalog["fixedDevotionals"]}
    for entry in fixed.values(): validate(entry)
    # Keep all dates before the refresh boundary. Explicitly curated dates always win.
    out={d:x for d,x in prior.items() if d<args.start}
    out.update(fixed)
    last_clip={}
    last_ref={}
    latest_category=None
    category_by_path={c["video"]:c["category"] for c in clips}
    never=dt.date.min
    def log(d,entry):
        nonlocal latest_category
        last_clip[verify_video(entry["video"])]=d
        last_ref[entry["reference"]]=d
        latest_category=category_by_path.get(entry["video"])
    for d in sorted(x for x in out if x<args.start): log(d,out[d])
    d=args.start
    while d<=args.through:
        if d in fixed: entry=fixed[d]
        else:
            # Avoid repeated clips for at least 7 days whenever the pool allows,
            # and prefer spacing the same scripture and theme apart.
            candidates=list(zip(clips,ids))
            remaining=[(c,h) for c,h in candidates if (d-last_clip.get(h,never)).days>=7]
            if remaining: candidates=remaining
            spaced=[(c,h) for c,h in candidates if (d-last_ref.get(c["reference"],never)).days>=4]
            if spaced: candidates=spaced
            different=[(c,h) for c,h in candidates if c["category"]!=latest_category]
            if different: candidates=different
            chosen,_=min(candidates,key=lambda ch:(last_clip.get(ch[1],never),last_ref.get(ch[0]["reference"],never)))
            entry={"date":str(d),**{k:chosen[k] for k in FIELDS}}
        out[d]=entry
        log(d,entry)
        d+=dt.timedelta(days=1)
    output={"schemaVersion":1,"devotionals":[out[d] for d in sorted(out)]}
    if any(b-a!=dt.timedelta(days=1) for a,b in zip(sorted(out),sorted(out)[1:])):
        raise ValueError("Schedule has a date gap; use the first missing day as --start")
    encoded=json.dumps(output,ensure_ascii=False,indent=2)+"\n"
    if len(encoded.encode("utf-8"))>=3000000: raise ValueError("Schedule exceeds app safety limit")
    (ROOT/"daily-content.json").write_text(encoded,encoding="utf-8")
    print(f"{len(out)} dated entries, {len(clips)} unique rotating clips, through {max(out)}")
if __name__=="__main__":main()
