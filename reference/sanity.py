# Sanity: offline facts that are known independently of this project.
from itertools import permutations
from ref import offline_sortable, sorter_wins
import time
# one stack: sortable iff avoids 231
def has231(p):
    n=len(p)
    return any(p[k]<p[i]<p[j] for i in range(n) for j in range(i+1,n) for k in range(j+1,n))
for n in range(1,7):
    for p in permutations(range(1,n+1)):
        assert offline_sortable(p,1) == (not has231(p)), p
print("k=1 agrees with Av(231) for n<=6")
t=time.time()
for n in range(1,8):
    c=sum(offline_sortable(p,2) for p in permutations(range(1,n+1)))
    print("k=2 n=%d sortable=%d"%(n,c), flush=True)
print(time.time()-t)
print("2435761 sortable by 2:", offline_sortable((2,4,3,5,7,6,1),2))
