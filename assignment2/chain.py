import json
from myhash import sha256
from blockchain.merkle import merkle_root
from . import transaction as tx
from .mysign import sign
from .transaction import require
from .wallet import read_json, save_json, private_key, get_account

def load(path):
    empty = {"blocks": [], "pending": [], "names": {}}
    return read_json(path, empty)
def records(items):
    rows = []
    for item in items:
        rows.append(json.dumps(item, sort_keys=True))
    return rows
def block_hash(block):
    fields = [
        str(block["number"]),
        str(block["time"]),
        str(block["prev_hash"]),
        str(block["merkle_root"]),
        str(block["validator"]),
    ]
    header = "|".join(fields)
    return sha256(header)
def make_block(number, prev_hash, validator, items):
    root = merkle_root(records(items))
    block = {
        "number": number,
        "time": tx.now(),
        "prev_hash": prev_hash,
        "merkle_root": root,
        "validator": validator,
        "transactions": items,
    }
    block["hash"] = block_hash(block)
    return block
def new_chain(path, address, name):
    first = tx.issue("genesis", address)
    genesis = make_block(0, "0" * 64, "", [first])
    state = {"blocks": [genesis], "pending": [], "names": {address: name}}
    save_json(path, state)
    return state
def transactions(blocks):
    for block in blocks:
        for item in block["transactions"]:
            yield block["number"], item
def utxo_of(blocks):
    utxo = {}
    for _, item in transactions(blocks):
        tx.apply(item, utxo)
    return utxo
def stakes_of(utxo):
    stakes = {}
    for coin in utxo.values():
        if coin["locked"]:
            owner = coin["address"]
            if owner not in stakes:
                stakes[owner] = 0
            stakes[owner] += coin["amount"]
    return stakes
def choose_validator(prev_hash, number, stakes):
    text = prev_hash + str(number)
    seed = int(sha256(text), 16)
    total_stake = sum(stakes.values())
    ticket = seed % total_stake
    limit = 0
    for address in sorted(stakes):
        limit += stakes[address]
        if ticket < limit:
            return address
def next_validator(state):
    blocks = state["blocks"]
    utxo = utxo_of(blocks)
    stakes = stakes_of(utxo)
    previous_hash = blocks[-1]["hash"]
    next_number = len(blocks)
    return choose_validator(previous_hash, next_number, stakes)
def used_refs(state):
    used = set()
    for item in state["pending"]:
        for entry in item["inputs"]:
            used.add(entry["ref"])
    return used
def check_names(names, funded):
    for address, name in names.items():
        if not isinstance(name, str) or not name.strip():
            return "invalid account name"
        if address not in funded:
            return f"missing faucet for {name}"
    for address in funded:
        if address not in names:
            return "funded address missing from accounts"
    if len(set(names.values())) != len(names):
        return "duplicate account name"
    return None
def pending_error(state):
    blocks = state["blocks"]
    confirmed = utxo_of(blocks)
    remaining = confirmed.copy()
    funded = set()
    for _, item in transactions(blocks):
        if item["type"] in ("genesis", "faucet"):
            funded.add(item["outputs"][0]["address"])
    for position, item in enumerate(state["pending"], start=1):
        try:
            require(item["type"] not in ("genesis", "reward"), "reserved transaction type")
            for entry in item["inputs"]:
                ref = entry["ref"]
                require(ref in confirmed, "input does not exist or is already spent")
                require(ref in remaining, "output used by a waiting transaction")
            tx.process(item, remaining, funded)
        except ValueError as error:
            return f"Pending {position}: {error}"
    return check_names(state["names"], funded)
def submit(state, item):
    trial = state.copy()
    trial["pending"] = state["pending"] + [item]
    error = pending_error(trial)
    if error:
        return error
    state["pending"].append(item)
    return None
def register(state, name, wallet_path):
    require(name and name not in state["names"].values(), "Empty or used name.")
    address = get_account(wallet_path, name)
    require(address not in state["names"], "Account already exists.")
    state["names"][address] = name
    faucet = tx.issue("faucet", address)
    state["pending"].append(faucet)
def select_inputs(state, sender, amount, need_locked):
    utxo = utxo_of(state["blocks"])
    used = used_refs(state)
    refs = []
    total = 0
    for ref, coin in utxo.items():
        if coin["address"] != sender:
            continue
        if ref in used:
            continue
        if coin["locked"] != need_locked:
            continue
        refs.append(ref)
        total += coin["amount"]
        if total >= amount:
            break
    return refs, total
def send(state, wallet_path, kind, sender, receiver, amount, note=""):
    if type(amount) is not int or amount <= 0:
        return "amount must be a positive whole number"
    if not isinstance(note, str):
        return "note must be text"
    if kind == "transfer" and sender == receiver:
        return "cannot send to yourself"
    key = private_key(wallet_path, sender)
    if not key:
        return "this wallet has no key for the sender"
    need_locked = kind == "unstake"
    refs, total = select_inputs(state, sender, amount, need_locked)
    if total < amount:
        return f"not enough coins: only {total} can be used"
    outputs = tx.outputs_for(kind, sender, receiver, amount, total)
    payment = tx.make_tx(kind, refs, outputs, note, key)
    return submit(state, payment)
def create_block(state, wallet_path):
    error = pending_error(state)
    require(not error, error)
    validator = next_validator(state)
    key = private_key(wallet_path, validator)
    if not key:
        return None
    blocks = state["blocks"]
    number = len(blocks)
    previous_hash = blocks[-1]["hash"]
    reward = tx.issue("reward", validator, f"block {number}")
    items = [reward] + state["pending"]
    block = make_block(number, previous_hash, validator, items)
    block["signature"] = sign(block["hash"], key)
    blocks.append(block)
    state["pending"] = []
    return block
