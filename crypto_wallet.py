"""
数字钱包 - 支持 BTC 和 ETH
"""
import hashlib
import secrets
import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import ecdsa
from eth_keys import keys
from eth_utils import to_checksum_address


@dataclass
class Transaction:
    """交易记录"""
    timestamp: str
    coin_type: str  # 'BTC' or 'ETH'
    transaction_type: str  # 'send' or 'receive'
    amount: float
    address: str
    tx_hash: Optional[str] = None


class CryptoWallet:
    """加密货币钱包类"""
    
    def __init__(self, wallet_name: str = "My Wallet"):
        self.wallet_name = wallet_name
        self.btc_address: Optional[str] = None
        self.btc_private_key: Optional[str] = None
        self.eth_address: Optional[str] = None
        self.eth_private_key: Optional[str] = None
        self.balances = {"BTC": 0.0, "ETH": 0.0}
        self.transactions: List[Transaction] = []
    
    def generate_btc_wallet(self) -> Dict[str, str]:
        """
        生成BTC钱包地址和私钥
        注意：这是简化版本，用于演示。生产环境请使用专业库如bitcoinlib
        """
        # 生成私钥（256位随机数）
        private_key_bytes = secrets.token_bytes(32)
        private_key_hex = private_key_bytes.hex()
        
        # 使用ECDSA生成公钥
        sk = ecdsa.SigningKey.from_string(private_key_bytes, curve=ecdsa.SECP256k1)
        vk = sk.get_verifying_key()
        public_key = b'\x04' + vk.to_string()
        
        # 生成地址（SHA256 -> RIPEMD160 -> Base58Check）
        sha256_hash = hashlib.sha256(public_key).digest()
        ripemd160 = hashlib.new('ripemd160')
        ripemd160.update(sha256_hash)
        hashed_public_key = ripemd160.digest()
        
        # 添加版本字节（主网为0x00）
        versioned_payload = b'\x00' + hashed_public_key
        
        # 计算校验和
        checksum = hashlib.sha256(hashlib.sha256(versioned_payload).digest()).digest()[:4]
        
        # 生成比特币地址（简化版）
        address_bytes = versioned_payload + checksum
        # 简化的Base58编码
        address = "1" + address_bytes.hex()[:32]
        
        self.btc_address = address
        self.btc_private_key = private_key_hex
        
        return {
            "address": address,
            "private_key": private_key_hex
        }
    
    def generate_eth_wallet(self) -> Dict[str, str]:
        """
        生成ETH钱包地址和私钥
        """
        # 生成私钥
        private_key_bytes = secrets.token_bytes(32)
        
        # 从私钥生成账户
        private_key = keys.PrivateKey(private_key_bytes)
        public_key = private_key.public_key
        
        # 生成以太坊地址
        address = public_key.to_checksum_address()
        
        self.eth_address = address
        self.eth_private_key = private_key_bytes.hex()
        
        return {
            "address": address,
            "private_key": self.eth_private_key
        }
    
    def get_balance(self, coin_type: str) -> float:
        """获取指定币种余额"""
        if coin_type.upper() not in self.balances:
            raise ValueError(f"不支持的币种: {coin_type}")
        return self.balances[coin_type.upper()]
    
    def add_funds(self, coin_type: str, amount: float, from_address: str = "外部地址"):
        """添加资金（模拟接收）"""
        if coin_type.upper() not in self.balances:
            raise ValueError(f"不支持的币种: {coin_type}")
        
        if amount <= 0:
            raise ValueError("金额必须大于0")
        
        self.balances[coin_type.upper()] += amount
        
        # 记录交易
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            coin_type=coin_type.upper(),
            transaction_type="receive",
            amount=amount,
            address=from_address,
            tx_hash=hashlib.sha256(f"{datetime.now().isoformat()}{amount}".encode()).hexdigest()[:16]
        )
        self.transactions.append(tx)
        
        print(f"✅ 已接收 {amount} {coin_type.upper()} 从 {from_address}")
    
    def send_funds(self, coin_type: str, amount: float, to_address: str):
        """发送资金"""
        if coin_type.upper() not in self.balances:
            raise ValueError(f"不支持的币种: {coin_type}")
        
        if amount <= 0:
            raise ValueError("金额必须大于0")
        
        if self.balances[coin_type.upper()] < amount:
            raise ValueError(f"余额不足。当前余额: {self.balances[coin_type.upper()]} {coin_type.upper()}")
        
        self.balances[coin_type.upper()] -= amount
        
        # 记录交易
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            coin_type=coin_type.upper(),
            transaction_type="send",
            amount=amount,
            address=to_address,
            tx_hash=hashlib.sha256(f"{datetime.now().isoformat()}{amount}".encode()).hexdigest()[:16]
        )
        self.transactions.append(tx)
        
        print(f"✅ 已发送 {amount} {coin_type.upper()} 到 {to_address}")
    
    def get_transaction_history(self, coin_type: Optional[str] = None) -> List[Dict]:
        """获取交易历史"""
        if coin_type:
            filtered_txs = [tx for tx in self.transactions if tx.coin_type == coin_type.upper()]
            return [asdict(tx) for tx in filtered_txs]
        return [asdict(tx) for tx in self.transactions]
    
    def export_wallet(self, filename: str):
        """导出钱包信息到JSON文件"""
        wallet_data = {
            "wallet_name": self.wallet_name,
            "btc_address": self.btc_address,
            "btc_private_key": self.btc_private_key,
            "eth_address": self.eth_address,
            "eth_private_key": self.eth_private_key,
            "balances": self.balances,
            "transactions": [asdict(tx) for tx in self.transactions]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(wallet_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 钱包已导出到 {filename}")
    
    def import_wallet(self, filename: str):
        """从JSON文件导入钱包"""
        with open(filename, 'r', encoding='utf-8') as f:
            wallet_data = json.load(f)
        
        self.wallet_name = wallet_data["wallet_name"]
        self.btc_address = wallet_data["btc_address"]
        self.btc_private_key = wallet_data["btc_private_key"]
        self.eth_address = wallet_data["eth_address"]
        self.eth_private_key = wallet_data["eth_private_key"]
        self.balances = wallet_data["balances"]
        self.transactions = [Transaction(**tx) for tx in wallet_data["transactions"]]
        
        print(f"✅ 钱包已从 {filename} 导入")
    
    def display_wallet_info(self):
        """显示钱包信息"""
        print("\n" + "="*60)
        print(f"💼 钱包名称: {self.wallet_name}")
        print("="*60)
        
        if self.btc_address:
            print(f"\n🟡 BTC 地址: {self.btc_address}")
            print(f"   余额: {self.balances['BTC']} BTC")
        
        if self.eth_address:
            print(f"\n🔷 ETH 地址: {self.eth_address}")
            print(f"   余额: {self.balances['ETH']} ETH")
        
        print("\n" + "="*60)


def main():
    """主函数 - 演示钱包功能"""
    print("🚀 欢迎使用加密货币钱包")
    print("="*60)
    
    # 创建钱包
    wallet = CryptoWallet("我的数字钱包")
    
    # 生成BTC钱包
    print("\n📝 生成BTC钱包...")
    btc_wallet = wallet.generate_btc_wallet()
    print(f"BTC地址: {btc_wallet['address']}")
    print(f"私钥: {btc_wallet['private_key'][:16]}... (已截断)")
    
    # 生成ETH钱包
    print("\n📝 生成ETH钱包...")
    eth_wallet = wallet.generate_eth_wallet()
    print(f"ETH地址: {eth_wallet['address']}")
    print(f"私钥: {eth_wallet['private_key'][:16]}... (已截断)")
    
    # 显示钱包信息
    wallet.display_wallet_info()
    
    # 模拟交易
    print("\n💰 模拟接收资金...")
    wallet.add_funds("BTC", 0.5, "外部BTC地址")
    wallet.add_funds("ETH", 2.0, "外部ETH地址")
    
    # 显示更新后的余额
    wallet.display_wallet_info()
    
    # 模拟发送资金
    print("\n💸 模拟发送资金...")
    try:
        wallet.send_funds("BTC", 0.1, "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
        wallet.send_funds("ETH", 0.5, "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb")
    except ValueError as e:
        print(f"❌ 错误: {e}")
    
    # 显示交易历史
    print("\n📜 交易历史:")
    print("-"*60)
    for tx in wallet.get_transaction_history():
        tx_type = "接收" if tx["transaction_type"] == "receive" else "发送"
        print(f"{tx['timestamp'][:19]} | {tx_type} {tx['amount']} {tx['coin_type']} | {tx['tx_hash']}")
    
    # 导出钱包
    print("\n💾 导出钱包...")
    wallet.export_wallet("wallet_backup.json")
    
    print("\n✨ 演示完成！")


if __name__ == "__main__":
    main()
