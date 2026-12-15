import time
from .block import difficulty_prefix,block_hash,reward_record
from .merkle import merkle_root
def mine_block(state,miner):
    records=[reward_record(miner)]+state["pending"]
    prev=state["blocks"][-1]
    block={"number":prev["number"]+1,"time":time.strftime("%Y-%m-%d %H:%M:%S"),"prev_hash":prev["hash"],"merkle_root":merkle_root(records),"miner":miner,"nonce":0,"records":records}
    while not block_hash(block).startswith(difficulty_prefix):
        block["nonce"]+=1
    block["hash"]=block_hash(block)
    state["blocks"].append(block)
    state["pending"]=[]
    return block