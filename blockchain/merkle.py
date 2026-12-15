from myhash import sha256
def next_level(level):
    if len(level)%2==1:
        level=level+[level[-1]]
    return [sha256(level[i]+level[i+1]) for i in range(0,len(level),2)]
def merkle_root(records):
    if not records:
        raise ValueError("No records")
    level=[sha256(r) for r in records]
    while len(level)>1:
        level=next_level(level)
    return level[0]
def merkle_proof(records,index):
    if index < 0 or index >= len(records):
        raise IndexError("Invalid index")
    level=[sha256(r) for r in records]
    proof=[]
    while len(level)>1:
        if len(level)%2==1:
            level=level+[level[-1]]
        if index%2==0:
            proof.append(("R",level[index+1]))
        else:
            proof.append(("L",level[index-1]))
        level=next_level(level)
        index=index//2
    return proof
def verify_proof(record,proof,root):
    h=sha256(record)
    for side,neighbour in proof:
        if side not in ("L", "R"):
            return False
        h=sha256(neighbour+h) if side=="L" else sha256(h+neighbour)
    return h==root