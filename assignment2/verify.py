from blockchain.merkle import merkle_root
from . import chain, transaction
from .transaction import require, FAUCET, GENESIS_STAKE, REWARD
from .mysign import verify
from .wallet import public_key

def check_header(block, number, previous):
    height = block["number"]
    require(type(height) is int and height == number, "wrong block number")
    require(block["prev_hash"] == previous, "wrong previous hash")
    rows = chain.records(block["transactions"])
    require(merkle_root(rows) == block["merkle_root"], "wrong Merkle root")
    require(chain.block_hash(block) == block["hash"], "wrong block hash")
def check_validator(block, utxo):
    stakes = chain.stakes_of(utxo)
    expected = chain.choose_validator(block["prev_hash"], block["number"], stakes)
    validator = block["validator"]
    require(validator == expected, "wrong validator")
    key = public_key(validator)
    valid = verify(block["hash"], block["signature"], key)
    require(valid, "wrong validator signature")
    reward = block["transactions"][0]
    require(reward["type"] == "reward", "reward must be first")
    receiver = reward["outputs"][0]["address"]
    require(receiver == validator, "wrong reward")
def check_supply(utxo, funded, number):
    faucet_count = len(funded) - 1
    expected = GENESIS_STAKE + FAUCET * faucet_count + REWARD * number
    actual = 0
    for coin in utxo.values():
        actual += coin["amount"]
    require(actual == expected, "wrong total number of coins")
def check_block(block, number, previous, utxo, funded, ids):
    check_header(block, number, previous)
    items = block["transactions"]
    if number == 0:
        require(block["validator"] == "", "wrong genesis")
        require(len(items) == 1, "wrong genesis")
        require(items[0]["type"] == "genesis", "wrong genesis")
    else:
        check_validator(block, utxo)
    for index, tx in enumerate(items):
        if index > 0:
            require(tx["type"] not in ("genesis", "reward"), "extra genesis or reward")
        transaction.process(tx, utxo, funded)
        require(tx["id"] not in ids, "repeated transaction")
        ids.add(tx["id"])
    check_supply(utxo, funded, number)
def find_error(blocks):
    if not blocks:
        return "Block 0: chain is empty"
    utxo = {}       
    funded = set()  
    ids = set()    
    previous = "0" * 64
    for number, block in enumerate(blocks):
        try:
            check_block(block, number, previous, utxo, funded, ids)
            previous = block["hash"]
        except ValueError as error:
            return f"Block {number}: {error}"
        except (KeyError, TypeError, IndexError, AttributeError):
            return f"Block {number}: damaged data"
    return None