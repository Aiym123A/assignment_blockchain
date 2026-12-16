import sys
from blockchain import storage
from blockchain.merkle import merkle_proof,verify_proof
from blockchain.mining import mine_block
from blockchain.verify import verify_message

MENU="""
=== My Blockchain ===
Author: Aiym Zhumagazina
Interface: handmade
Miner: {}   File: {}   Blocks: {}
1. Add a record
2. Show waiting records
3. Mine
4. Verify
5. Show blocks and block details
6. Check a record with a Merkle proof
0. Exit"""

def ask_int(text,limit):
    n=input(text).strip()
    if n.isascii() and n.isdigit() and int(n)<limit:
        return int(n)
    print("No such number.")
    return None
def add_record(path):
    record=input("Record (for example Alice -> Bob: 30): ").strip()
    if record=="":
        print("Empty record, nothing added.")
        return
    state=storage.load(path)
    state["pending"].append(record)
    storage.save(path,state)
    print(f"Added. Waiting records: {len(state['pending'])}")
def show_pending(state):
    if not state["pending"]:
        print("No waiting records.")
    for i,r in enumerate(state["pending"]):
        print(f"  {i}. {r}")
def mine(path,miner):
    state=storage.load(path)
    print("Mining...")
    b=mine_block(state,miner)
    storage.save(path,state)
    print(f"Block number : {b['number']}")
    print(f"Records      : {len(b['records'])}")
    print(f"Merkle root  : {b['merkle_root']}")
    print(f"Found number : {b['nonce']}")
    print(f"Block hash   : {b['hash']}")
def show_blocks(state):
    blocks=state["blocks"]
    for b in blocks:
        print(f"  #{b['number']}  miner={b['miner']}  records={len(b['records'])}  hash={b['hash']}")
    n=ask_int("Block number for details: ",len(blocks))
    if n is None:
        return
    b=blocks[n]
    for key in ["number","time","prev_hash","merkle_root","miner","nonce","hash"]:
        print(f"  {key}: {b[key]}")
    print("  records:")
    for i,r in enumerate(b["records"]):
        print(f"    {i}. {r}")
def check_proof(state):
    n=ask_int("Block number: ",len(state["blocks"]))
    if n is None:
        return
    block=state["blocks"][n]
    records=block["records"]
    for i,r in enumerate(records):
        print(f"  {i}. {r}")
    i=ask_int("Record number: ",len(records))
    if i is None:
        return
    proof=merkle_proof(records,i)
    print(f"Record : {records[i]}")
    print("Proof (neighbour hashes from the leaf to the root):")
    for side,h in proof:
        print("  left " if side=="L" else "  right",h)
    print(f"Root in header: {block['merkle_root']}")
    if verify_proof(records[i],proof,block["merkle_root"]):
        print(f"The record belongs to block {n}")
    else:
        print(f"The record does NOT belong to block {n}")
def main():
    miner=sys.argv[1] if len(sys.argv)>1 else input("Miner name: ").strip() or "Miner1"
    path=sys.argv[2] if len(sys.argv)>2 else "chain.json"
    storage.open_chain(path,miner)
    while True:
        state=storage.load(path)
        print(MENU.format(miner,path,len(state["blocks"])))
        choice=input("> ").strip()
        state=storage.load(path)
        if choice=="1":
            add_record(path)
        elif choice=="2":
            show_pending(state)
        elif choice=="3":
            mine(path,miner)
        elif choice=="4":
            print(verify_message(state["blocks"]))
        elif choice=="5":
            show_blocks(state)
        elif choice=="6":
            check_proof(state)
        elif choice=="0":
            break
        else:
            print("Unknown command.")
            
if __name__=="__main__":
    main()