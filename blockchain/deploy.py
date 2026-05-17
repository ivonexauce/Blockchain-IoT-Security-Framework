"""
deploy.py — Contract deployment script (Web3.py)
Deploys DeviceRegistry and AuditLog contracts to a local Ethereum node.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

RPC_URL = os.getenv("ETH_RPC", "http://127.0.0.1:8545")
CONTRACTS_DIR = os.path.join(os.path.dirname(__file__), "..", "contracts")


def load_contract_source(name: str) -> str:
    path = os.path.join(CONTRACTS_DIR, name)
    with open(path) as f:
        return f.read()


def compile_with_solc(source: str) -> tuple[bytes, bytes]:
    import subprocess
    result = subprocess.run(
        ["npx", "solc", "--bin", "--abi", "--standard-json"],
        input=json.dumps({
            "language": "Solidity",
            "sources": {"input.sol": {"content": source}},
            "settings": {"outputSelection": {"*": {"*": ["abi", "evm.bytecode.object"]}}},
        }),
        capture_output=True,
        text=True,
        timeout=60,
    )
    output = json.loads(result.stdout)
    contract = list(output["contracts"]["input.sol"].values())[0]
    abi = contract["abi"]
    bytecode = contract["evm"]["bytecode"]["object"]
    return json.dumps(abi), bytecode


def deploy_contract(w3: Web3, abi: str, bytecode: str) -> str:
    account = w3.eth.accounts[0]
    contract = w3.eth.contract(abi=json.loads(abi), bytecode=bytecode)
    tx_hash = contract.constructor().transact({"from": account, "gas": 3000000})
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt.contractAddress


def main():
    print("=" * 60)
    print("  Smart Contract Deployer — UMBA Security Framework")
    print("=" * 60)

    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        print(f"[ERROR] Cannot connect to {RPC_URL}. Start Hardhat first.")
        sys.exit(1)

    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    print(f"[✓] Connected. Block: {w3.eth.block_number}")
    print(f"[✓] Deployer: {w3.eth.accounts[0]}")

    registry_source = load_contract_source("DeviceRegistry.sol")
    audit_source = load_contract_source("AuditLog.sol")

    print("[*] Compiling DeviceRegistry.sol...")
    abi_reg, bin_reg = compile_with_solc(registry_source)
    addr_reg = deploy_contract(w3, abi_reg, bin_reg)
    print(f"[✓] DeviceRegistry deployed at: {addr_reg}")

    print("[*] Compiling AuditLog.sol...")
    abi_audit, bin_audit = compile_with_solc(audit_source)
    addr_audit = deploy_contract(w3, abi_audit, bin_audit)
    print(f"[✓] AuditLog deployed at: {addr_audit}")

    artifacts = {
        "chainId": w3.eth.chain_id,
        "DeviceRegistry": {"address": addr_reg, "abi": json.loads(abi_reg)},
        "AuditLog": {"address": addr_audit, "abi": json.loads(abi_audit)},
    }
    os.makedirs("artifacts", exist_ok=True)
    with open("artifacts/deployment.json", "w") as f:
        json.dump(artifacts, f, indent=2)
    print("[✓] Artifacts saved to artifacts/deployment.json")


if __name__ == "__main__":
    main()
