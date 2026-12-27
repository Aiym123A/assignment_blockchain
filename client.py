import sys
from pathlib import Path
from copy import deepcopy
from blockchain.merkle import merkle_proof, verify_proof
from assignment2 import chain, transaction, wallet
from assignment2.myrsa import decrypt
from assignment2.transaction import require
from assignment2.verify import find_error

MENU = """
=== My Blockchain 
Author: Aiym Zhumagazina | Assignment 2 | Proof of Stake ===
File: {}   Blocks: {}
1. Create account   5. Unstake        9. Find transaction
2. Balances         6. Create block  10. Account history
3. Send             7. Verify        11. Merkle proof
4. Stake            8. Show blocks   12. Pending
13. Inbox           0. Exit"""
ACTIONS = {"3": "transfer", "4": "stake", "5": "unstake"}

def ask_int(prompt, limit):
    text = input(prompt).strip()
    require(text.isdecimal(), "No such number.")
    number = int(text)
    require(number < limit, "No such number.")
    return number
def ask_address(state, prompt="Account: "):
    name = input(prompt).strip()
    for address, owner in state["names"].items():
        if name == owner:
            return address
    raise ValueError("No such account.")
def label(state, address):
    if not address:
        return "genesis"
    name = state["names"][address]
    key = address.split(":")[1]
    return f"{name} ({key[:4]}…{key[-4:]})"
def balance(state, address):
    utxo = chain.utxo_of(state["blocks"])
    used = chain.used_refs(state)
    available = 0
    reserved = 0
    locked = 0
    for ref, coin in utxo.items():
        if coin["address"] != address:
            continue
        if coin["locked"]:
            locked += coin["amount"]
        elif ref in used:
            reserved += coin["amount"]
        else:
            available += coin["amount"]

    total = available + reserved + locked
    return total, available, reserved, locked
def show_balance(state, address):
    total, available, reserved, locked = balance(state, address)
    print(label(state, address),
          f" Balance: {total}  Available: {available}  Reserved: {reserved}  Locked: {locked}")
def show_tx(state, tx):
    note = tx["note"]
    if not isinstance(note, str):
        note = "[encrypted]"
    print(tx["type"], "id:", tx["id"])
    print("  timestamp:", tx["timestamp"], " note:", note)
    for entry in tx["inputs"]:
        print("  in :", entry["ref"])
    for coin in tx["outputs"]:
        owner = label(state, coin["address"])
        status = "(locked)" if coin["locked"] else ""
        print("  out:", coin["amount"], "->", owner, status)
def show_proof(block):
    rows = chain.records(block["transactions"])
    index = ask_int("Transaction number: ", len(rows))
    path = merkle_proof(rows, index)
    for side, neighbour in path:
        direction = "left" if side == "L" else "right"
        print(direction, neighbour)
    valid = verify_proof(rows[index], path, block["merkle_root"])
    print("Belongs to the block:", valid)
def show_blocks(state, proof=False):
    blocks = state["blocks"]
    for block in blocks:
        owner = label(state, block["validator"])
        count = len(block["transactions"])
        print(f"#{block['number']}  validator={owner}  transactions={count}")
    number = ask_int("Block number: ", len(blocks))
    block = blocks[number]
    for field in ("number", "time", "prev_hash", "merkle_root", "hash"):
        print(field, block[field])
    print("validator:", label(state, block["validator"]))
    for index, tx in enumerate(block["transactions"]):
        print(index, end=". ")
        show_tx(state, tx)
    if proof:
        show_proof(block)
def find_tx(state):
    wanted = input("Transaction ID: ").strip()
    for tx in state["pending"]:
        if tx["id"] == wanted:
            print("Status: waiting")
            show_tx(state, tx)
            return
    for number, tx in chain.transactions(state["blocks"]):
        if tx["id"] == wanted:
            print("Status: confirmed, block", number)
            show_tx(state, tx)
            return
    print("Not found.")
def history(state):
    address = ask_address(state)
    show_balance(state, address)
    print(f"{'Block':<6} {'Type':<12} {'From / To':<30} Amount")
    utxo = {}
    for number, tx in chain.transactions(state["blocks"]):
        sender = None
        if tx["inputs"]:
            ref = tx["inputs"][0]["ref"]
            sender = utxo[ref]["address"]
        transaction.apply(tx, utxo)
        payment = tx["outputs"][0]
        receiver = payment["address"]
        if address not in (sender, receiver):
            continue
        kind = tx["type"]
        amount = payment["amount"]
        other = "-"
        if kind == "transfer" and sender == address:
            other = "to " + label(state, receiver)
            amount = -amount
        elif kind == "transfer":
            other = "from " + label(state, sender)
        if kind in ("stake", "unstake"):
            shown = str(amount)
        else:
            shown = f"{amount:+}"
        print(f"{number:<6} {kind:<12} {other:<30} {shown}")
def inbox(state, keys):
    address = ask_address(state, "Recipient: ")
    key = wallet.private_key(keys, address)
    require(key, "recipient key is not in this wallet")
    found = False
    for number, tx in chain.transactions(state["blocks"]):
        if tx["type"] != "transfer":
            continue
        if tx["outputs"][0]["address"] != address:
            continue
        note = tx["note"]
        if not note:
            continue
        if isinstance(note, list):
            note = decrypt(note, key)
        print(f"Block {number}  Message: {note}")
        found = True
    if not found:
        print("No confirmed messages.")
def change(state, keys, choice):
    if choice == "1":
        name = input("Name: ").strip()
        chain.register(state, name, keys)
        return "Created. 100 coins arrive with the next block."
    if choice == "6":
        block = chain.create_block(state, keys)
        if not block:
            validator = chain.next_validator(state)
            raise ValueError("It is the turn of " + label(state, validator))
        owner = label(state, block["validator"])
        return f"Block {block['number']} by {owner}"
    kind = ACTIONS[choice]
    sender = ask_address(state)
    receiver = sender
    note = ""
    if kind == "transfer":
        receiver = ask_address(state, "To: ")
    text = input("Amount: ").strip()
    if kind == "transfer":
        note = input("Public note (optional): ")
    require(text.isdecimal(), "amount must be a positive whole number")
    amount = int(text)
    error = chain.send(state, keys, kind, sender, receiver, amount, note)
    require(not error, error)
    return "Waiting. ID: " + state["pending"][-1]["id"]
def save_change(state, path, keys, choice):
    original = deepcopy(state)
    message = change(state, keys, choice)
    if choice == "6":
        error = find_error(state["blocks"])
    else:
        error = chain.pending_error(state)
    require(not error, error)
    if chain.load(path) != original:
        raise ValueError("Another client changed the file. Please try again.")
    wallet.save_json(path, state)
    print(message)
def command(choice, path, keys):
    state = chain.load(path)
    error = find_error(state["blocks"])
    require(not error, error)
    error = chain.pending_error(state)
    require(not error, error)
    if choice in ("1", "6") or choice in ACTIONS:
        save_change(state, path, keys, choice)
    elif choice == "2":
        print("Balance = Available + Reserved + Locked")
        for address in state["names"]:
            show_balance(state, address)
    elif choice == "7":
        print("Blockchain is valid. Pending transactions checked.")
    elif choice == "8":
        show_blocks(state)
    elif choice == "9":
        find_tx(state)
    elif choice == "10":
        history(state)
    elif choice == "11":
        show_blocks(state, proof=True)
    elif choice == "12":
        print("Waiting:", len(state["pending"]))
        for tx in state["pending"]:
            show_tx(state, tx)
    elif choice == "13":
        inbox(state, keys)
    else:
        print("Unknown command")
    validator = chain.next_validator(state)
    print("Next validator:", label(state, validator))
def main():
    data = Path(__file__).parent / "assignment2" / "data"
    data.mkdir(exist_ok=True)
    path = data / "chain2.json"
    keys = data / "wallet.json"
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    if len(sys.argv) > 2:
        keys = Path(sys.argv[2])
    require(path.resolve() != keys.resolve(), "Choose different files for chain and wallet.")
    if not path.exists():
        victor = wallet.get_account(keys, "Victor")
        chain.new_chain(path, victor, "Victor")
        print("Genesis created. Victor has 50 locked coins.")
    while True:
        state = chain.load(path)
        print(MENU.format(path.name, len(state["blocks"])))
        choice = input("> ").strip()
        if choice == "0":
            return
        try:
            command(choice, path, keys)
        except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError) as error:
            print("Rejected:", error)
def run():
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("Exit")
    except (ValueError, OSError, KeyError, TypeError) as error:
        print("Check wallet and chain files:", error)

if __name__ == "__main__":
    run()