from process_kernel import Kernel
k = Kernel()
a = k.spawn(2)
b = k.spawn(1)
assert [k.tick(), k.tick(), k.tick(), k.tick()] == [a, b, a, None]
assert k.table[a]['state'] == 'exited'
print('Kernel tests passed')
