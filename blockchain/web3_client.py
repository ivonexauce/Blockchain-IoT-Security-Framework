"""
web3_client.py — Ethereum RPC client wrapper
Singleton Web3 client with connection management.
"""

import os
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

RPC_URL = os.getenv("ETH_RPC", "http://127.0.0.1:8545")
CHAIN_ID = int(os.getenv("ETH_CHAIN_ID", "31337"))


class Web3Client:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialised = False
        return cls._instance

    def __init__(self):
        if self._initialised:
            return
        self.rpc_url = RPC_URL
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self._initialised = True

    @property
    def is_connected(self) -> bool:
        return self.w3.is_connected()

    @property
    def account(self) -> str | None:
        if not self.is_connected or not self.w3.eth.accounts:
            return None
        return self.w3.eth.accounts[0]

    @property
    def block_number(self) -> int:
        return self.w3.eth.block_number

    def get_contract(self, address: str, abi: list) -> object | None:
        if not self.is_connected:
            return None
        return self.w3.eth.contract(
            address=Web3.to_checksum_address(address),
            abi=abi,
        )

    def send_transaction(self, tx_data: dict) -> str | None:
        try:
            tx = self.w3.eth.send_transaction(tx_data)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx)
            return receipt.transactionHash.hex()
        except Exception as e:
            print(f"[ERROR] Transaction failed: {e}")
            return None
