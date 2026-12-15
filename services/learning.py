"""Exercise loading, answer checking and simple progress calculations."""
import random
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts.validate_content import load_content

CONTENT = load_content()

def normalize(value: str) -> str:
    return " ".join(value.casefold().split())

def is_correct(exercise: dict, answer: str) -> bool:
    typ=exercise["type"]
    if typ=="fill_blank": return normalize(answer) in {normalize(exercise["answer"]),*(normalize(x) for x in exercise.get("accepted",[]))}
    if typ=="build_sentence": return normalize(answer)==normalize(exercise["answer"])
    return answer==exercise["answer"]

def choose(level: str, count: int=10, topic: str|None=None) -> list[dict]:
    pool=[x for x in CONTENT if x.get("active",True) and x["level"]==level and (not topic or x["topic"]==topic)]
    random.shuffle(pool)
    return pool[:min(count,len(pool))]

def exercise_by_id(exercise_id: str):
    return next((x for x in CONTENT if x["id"]==exercise_id),None)

def percent(correct: int,total: int) -> int:
    return round(correct*100/total) if total else 0

def streak(dates: set[date], today: date) -> int:
    day=today if today in dates else today-timedelta(days=1)
    count=0
    while day in dates: count+=1; day-=timedelta(days=1)
    return count

def daily_minutes(seconds: int) -> int:
    return max(0,seconds)//60

def local_day(utc_datetime, timezone: str) -> date:
    return utc_datetime.astimezone(ZoneInfo(timezone)).date()

def leitner_transition(box: int, correct: bool) -> tuple[int,int]:
    box=min(5,box+1) if correct else 1
    return box,(0,1,3,7,14)[box-1]

def due_exercises(items: list[tuple[str,str]], now: datetime | None = None) -> list[str]:
    now=(now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    due=[]
    for exercise_id, stamp in items:
        parsed=datetime.fromisoformat(stamp.replace("Z","+00:00"))
        if parsed.tzinfo is None: parsed=parsed.replace(tzinfo=timezone.utc)
        if parsed.astimezone(timezone.utc)<=now: due.append(exercise_id)
    return due
