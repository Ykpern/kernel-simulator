"""Round-robin CPU accounting with turnaround and context-switch count."""

from collections import deque

def analyze(data):
    remaining={p["name"]:p["burst"] for p in data["processes"]}
    if any(x<=0 for x in remaining.values()): raise ValueError("Invalid burst")
    queue=deque(remaining)
    trace=[]; finish={}; switches=0
    for tick in range(data["ticks"]):
        if not queue: trace.append(None); continue
        name=queue.popleft()
        if trace and trace[-1] not in {None,name}: switches+=1
        trace.append(name); remaining[name]-=1
        if remaining[name]: queue.append(name)
        else: finish[name]=tick+1
    wait={p["name"]:finish[p["name"]]-p["burst"] for p in data["processes"] if p["name"] in finish}
    return {"timeline":trace,"completion":finish,"waiting":wait,"context_switches":switches,"idle_ticks":trace.count(None)}
