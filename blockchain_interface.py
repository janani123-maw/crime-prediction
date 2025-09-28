"""
blockchain_interface.py
Provides a lightweight interface to record incident summaries to an Ethereum-compatible chain.
Uses web3.py. For demonstration this uses a configuration placeholder and expects
the user to replace RPC_URL and PRIVATE_KEY with secure values in production.
"""
from web3 import Web3
from pathlib import Path
import json
import time

CONFIG_PATH = Path("config")
CONFIG_PATH.mkdir(exist_ok=True)
CONF_FILE = CONFIG_PATH / "chain_config.json"

DEFAULT_CONF = {
    "rpc_url": "https://your-ethereum-node.example",  # replace with actual node
    "chain_id": 1,
    "contract_address": None,
    "private_key": None,
    "account_address": None,
    "gas": 300000,
    "gas_price_gwei": 5
}

def load_config():
    if not CONF_FILE.exists():
        with open(CONF_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONF, f, indent=2)
        raise FileNotFoundError(f"Config template written to {CONF_FILE}. Please fill with real values.")
    with open(CONF_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

class ChainRecorder:
    def __init__(self, config):
        self.config = config
        rpc = config.get("rpc_url")
        if not rpc:
            raise ValueError("rpc_url not configured")
        self.w3 = Web3(Web3.HTTPProvider(rpc))
        self.account = config.get("account_address")
        self.private_key = config.get("private_key")
        self.chain_id = config.get("chain_id", 1)
        self.gas = config.get("gas", 200000)
        self.gas_price_gwei = config.get("gas_price_gwei", 5)
        if not self.w3.isConnected():
            raise ConnectionError("Unable to connect to blockchain node.")

    def record_incident(self, incident_summary):
        """
        Records a short incident summary as a transaction.
        For production use a proper smart contract. Here we send a transaction with data payload.
        """
        if not self.private_key or not self.account:
            raise ValueError("Account or private key not configured.")
        nonce = self.w3.eth.get_transaction_count(self.account)
        tx = {
            "nonce": nonce,
            "to": self.account,  # self-send; data carries the message
            "value": 0,
            "gas": self.gas,
            "gasPrice": self.w3.toWei(self.gas_price_gwei, "gwei"),
            "chainId": self.chain_id,
            "data": self.w3.toHex(text=incident_summary[:1024])  # limit length
        }
        signed = self.w3.eth.account.sign_transaction(tx, private_key=self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        receipt = self._wait_for_receipt(tx_hash)
        return receipt

    def _wait_for_receipt(self, tx_hash, timeout=120):
        start = time.time()
        while time.time() - start < timeout:
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            if receipt:
                return dict(receipt)
            time.sleep(2)
        raise TimeoutError("Timed out waiting for transaction receipt.")

if __name__ == "__main__":
    try:
        conf = load_config()
    except FileNotFoundError as e:
        print(e)
        exit(1)
    recorder = ChainRecorder(conf)
    sample = "Incident record: theft at Downtown at 2023-11-05T22:14:00 - severity medium"
    print("Recording to chain...")
    receipt = recorder.record_incident(sample)
    print("Receipt:", receipt)
