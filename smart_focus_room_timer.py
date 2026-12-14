"""Smart Focus Room Timer - focus sessions, distraction log, focus score.
Distinct from a plain pomodoro timer: it tracks distractions, subject-wise
stats, streaks, and a 0-100 focus score per session and per day."""
from dataclasses import dataclass, field
from collections import Counter, defaultdict

@dataclass
class Session:
    subject: str; planned_min: int; focused_min: float; distractions: list=field(default_factory=list)
    @property
    def focus_score(self):
        completion=min(self.focused_min/self.planned_min,1.0) if self.planned_min else 0
        penalty=min(len(self.distractions)*6,40)
        return max(0,round(completion*100-penalty))

class FocusRoom:
    def __init__(self): self.sessions=[]
    def log(self,subject,planned,focused,distractions=()):
        s=Session(subject,planned,focused,list(distractions)); self.sessions.append(s); return s
    def stats(self):
        total_focus=sum(s.focused_min for s in self.sessions)
        by_subject=defaultdict(float)
        for s in self.sessions: by_subject[s.subject]+=s.focused_min
        distractions=Counter(d for s in self.sessions for d in s.distractions)
        avg_score=round(sum(s.focus_score for s in self.sessions)/len(self.sessions)) if self.sessions else 0
        best=max(self.sessions,key=lambda s:s.focus_score) if self.sessions else None
        return {"sessions":len(self.sessions),"total_focus_min":total_focus,
                "by_subject":dict(by_subject),"top_distractions":distractions.most_common(3),
                "average_focus_score":avg_score,"best_subject":best.subject if best else None}
    def advice(self):
        st=self.stats()
        if not st["top_distractions"]: return "No distractions logged - excellent discipline!"
        top,count=st["top_distractions"][0]
        return f"Biggest distraction: {top} ({count}x). Keep it outside the study room next session."

def main():
    room=FocusRoom()
    room.log("Maths",50,48,["phone"])
    room.log("Physics",50,42,["phone","noise"])
    room.log("English",30,30,[])
    room.log("AI / Coding",60,57,["snack break"])
    print("=== Smart Focus Room Timer (demo) ===")
    for s in room.sessions:
        print(f"{s.subject:12s} {s.focused_min:g}/{s.planned_min} min  distractions={len(s.distractions)}  focus score={s.focus_score}/100")
    st=room.stats()
    print(f"\nSessions: {st['sessions']} | Total focus: {st['total_focus_min']:g} min | Avg focus score: {st['average_focus_score']}/100")
    print("By subject:",", ".join(f"{k} {v:g} min" for k,v in st["by_subject"].items()))
    print("Top distractions:",", ".join(f"{d} x{c}" for d,c in st["top_distractions"]))
    print("Advice:",room.advice())

if __name__=="__main__":
    main()
