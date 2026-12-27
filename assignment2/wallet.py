import json
from pathlib import Path
from .myrsa import generate_keys

def read_json(path, default):
    path = Path(path)
    if not path.exists():
        return default
    text = path.read_text(encoding="utf-8")
    return json.loads(text)
def save_json(path, data):
    temp = Path(str(path) + ".tmp")
    text = json.dumps(data, indent=2)
    temp.write_text(text, encoding="utf-8")
    temp.replace(path)
def public_key(address):
    e_text, n_text = address.split(":")
    e = int(e_text, 16)
    n = int(n_text, 16)
    if e != 65537 or n.bit_length() != 512:
        raise ValueError("invalid account address")
    if address != f"{e:x}:{n:x}":
        raise ValueError("invalid account address")
    return e, n
def load_wallet(path):
    wallet = read_json(path, {})
    if not isinstance(wallet, dict):
        raise ValueError("Invalid wallet file")
    for account in wallet.values():
        if not isinstance(account, dict):
            raise ValueError("Invalid wallet file")
        if "address" not in account or "d" not in account:
            raise ValueError("Invalid wallet file")
    return wallet
def get_account(path, name):
    wallet = load_wallet(path)
    if name in wallet:
        return wallet[name]["address"]
    public, private = generate_keys()
    e, n = public
    d, _ = private
    address = f"{e:x}:{n:x}"
    wallet[name] = {"address": address, "d": d}
    save_json(path, wallet)
    return address
def private_key(path, address):
    wallet = load_wallet(path)
    for account in wallet.values():
        if account["address"] == address:
            _, n = public_key(address)
            return account["d"], n
    return None