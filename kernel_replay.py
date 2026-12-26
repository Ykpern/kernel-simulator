"""Schedule an explicit set of simulated processes, record per-process execution ticks and completion times, and analyze CPU utilization."""
from process_kernel import Kernel
from collections import Counter

def base_run(data):
    k = Kernel()
    names = {k.spawn(p['burst']): p['name'] for p in data['processes']}
    completion = {}
    trace = []
    for tick in range(data['ticks']):
        pid = k.tick()
        trace.append(names.get(pid, 'idle'))
        if pid and k.table[pid]['state'] == 'exited':
            completion[names[pid]] = tick + 1
    counts = Counter(trace)
    return {'timeline': trace, 'completion': completion, 'execution': dict(counts), 'utilization': round(1 - counts['idle'] / max(1, len(trace)), 4), 'unfinished': [n for id, n in names.items() if k.table[id]['state'] != 'exited']}


from process_accounting import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
