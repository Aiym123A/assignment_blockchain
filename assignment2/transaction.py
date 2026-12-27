import json
import time
from myhash import sha256
from .mysign import sign, verify
from .wallet import public_key

GENESIS_STAKE = 50
FAUCET = 100
REWARD = 10
ISSUE = {"genesis": GENESIS_STAKE, "faucet": FAUCET, "reward": REWARD}
def require(condition, reason):
    if not condition:
        raise ValueError(reason)
def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")
def output(address, amount, locked=False):
    return {"address": address, "amount": amount, "locked": locked}
def outputs_for(kind, sender, receiver, amount, total):
    lock_payment = kind == "stake"
    outputs = [output(receiver, amount, lock_payment)]
    change = total - amount
    if change > 0:
        lock_change = kind == "unstake"
        outputs.append(output(sender, change, lock_change))
    return outputs
def tx_id(tx):
    refs = []
    for entry in tx["inputs"]:
        refs.append(entry["ref"])
    fields = [tx["type"], refs, tx["outputs"], tx["note"], tx["timestamp"]]
    text = json.dumps(fields, sort_keys=True)
    return sha256(text)
def make_tx(kind, refs, outputs, note="", key=None):
    inputs = []
    for ref in refs:
        inputs.append({"ref": ref})
    tx = {
        "type": kind,
        "inputs": inputs,
        "outputs": outputs,
        "note": note,
        "timestamp": now(),
    }
    tx["id"] = tx_id(tx)
    for entry in inputs:
        entry["signature"] = sign(tx["id"], key)
    return tx
def issue(kind, address, note=""):
    locked = kind == "genesis"
    coin = output(address, ISSUE[kind], locked)
    return make_tx(kind, [], [coin], note)
def apply(tx, utxo):
    for entry in tx["inputs"]:
        del utxo[entry["ref"]]
    for index, coin in enumerate(tx["outputs"]):
        ref = f"{tx['id']}:{index}"
        utxo[ref] = coin
def valid_note(note, receiver):
    if isinstance(note, str):
        return True
    if not isinstance(note, list) or not note:
        return False
    _, n = public_key(receiver)
    for value in note:
        if type(value) is not int or not 0 <= value < n:
            return False
    return True
def check_inputs(tx, utxo):
    missing = "input does not exist or is already spent"
    require(tx["inputs"], missing)
    seen = set()
    for entry in tx["inputs"]:
        ref = entry["ref"]
        require(ref in utxo, missing)
        require(ref not in seen, "the same output is used twice")
        seen.add(ref)
    first_ref = tx["inputs"][0]["ref"]
    sender = utxo[first_ref]["address"]
    key = public_key(sender)
    need_locked = tx["type"] == "unstake"
    total = 0
    for entry in tx["inputs"]:
        coin = utxo[entry["ref"]]
        require(coin["address"] == sender, "input does not belong to the sender")
        signed = verify(tx["id"], entry["signature"], key)
        require(signed, "wrong signature")
        require(coin["locked"] == need_locked, "only unstake spends locked coins")
        total += coin["amount"]
    return sender, total
def check_outputs(outputs):
    require(outputs, "missing output")
    total = 0
    for coin in outputs:
        amount = coin["amount"]
        valid = type(amount) is int and amount > 0
        require(valid, "amount must be a positive whole number")
        require(type(coin["locked"]) is bool, "invalid lock flag")
        total += amount
    return total
def validate(tx, utxo):
    kind = tx["type"]
    outputs = tx["outputs"]
    require(tx["id"] == tx_id(tx), "wrong transaction id")
    total_out = check_outputs(outputs)
    receiver = outputs[0]["address"]
    amount = outputs[0]["amount"]
    public_key(receiver)
    if kind in ISSUE:
        expected = output(receiver, ISSUE[kind], kind == "genesis")
        require(not tx["inputs"], f"wrong {kind} transaction")
        require(outputs == [expected], f"wrong {kind} transaction")
        return
    require(kind in ("transfer", "stake", "unstake"), "wrong transaction type")
    sender, total_in = check_inputs(tx, utxo)
    require(total_in == total_out, "sum of inputs is not equal to sum of outputs")
    expected = outputs_for(kind, sender, receiver, amount, total_in)
    require(outputs == expected, "wrong change or locked amount")
    if kind == "transfer":
        require(sender != receiver, "cannot send to yourself")
        require(valid_note(tx["note"], receiver), "invalid note")
        return
    require(sender == receiver, "stake and unstake must keep the same owner")
    if kind == "unstake":
        locked = 0
        for coin in utxo.values():
            if coin["locked"]:
                locked += coin["amount"]
        require(amount < locked, "no locked coins would remain in the system")
def process(tx, utxo, funded):
    validate(tx, utxo)
    receiver = tx["outputs"][0]["address"]
    if tx["type"] in ("genesis", "faucet"):
        require(receiver not in funded, "extra faucet")
        funded.add(receiver)
    else:
        require(receiver in funded, "missing faucet for recipient")
    apply(tx, utxo)