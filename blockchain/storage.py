import json
import os
import time
from .block import genesis_message,genesis_prev_hash,block_hash
from .merkle import merkle_root
def empty_state():
    return {"blocks":[],"pending":[]}
def load(path):
    if not os.path.exists(path):
        return empty_state()
    with open(path,"r",encoding="utf-8") as f:
        return json.load(f)
def save(path,state):
    tmp=path+".tmp"
    with open(tmp,"w",encoding="utf-8") as f:
        json.dump(state,f,indent=2,ensure_ascii=False)
    os.replace(tmp,path)
def make_genesis(miner):
    records=[genesis_message]
    block={
        "number":0,
        "time":time.strftime("%Y-%m-%d %H:%M:%S"),
        "prev_hash":genesis_prev_hash,
        "merkle_root":merkle_root(records),
        "miner":miner,
        "nonce":0,
        "records":records,
    }
    block["hash"]=block_hash(block)
    return block
def open_chain(path,miner):
    state=load(path)
    if len(state["blocks"])==0:
        state["blocks"].append(make_genesis(miner))
        save(path,state)
    return state