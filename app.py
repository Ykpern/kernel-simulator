from collections import deque

class Kernel:

    def __init__(self):
        self.table = {}
        self.ready = deque()
        self.next_pid = 1

    def spawn(self, ticks):
        if ticks < 1:
            raise ValueError('Positive runtime')
        pid = self.next_pid
        self.next_pid += 1
        self.table[pid] = {'remaining': ticks, 'state': 'ready'}
        self.ready.append(pid)
        return pid

    def tick(self):
        if not self.ready:
            return None
        pid = self.ready.popleft()
        p = self.table[pid]
        p['remaining'] -= 1
        if p['remaining']:
            self.ready.append(pid)
        else:
            p['state'] = 'exited'
        return pid
if __name__ == '__main__':
    k = Kernel()
    k.spawn(3)
    k.spawn(2)
    print([k.tick() for _ in range(6)])
