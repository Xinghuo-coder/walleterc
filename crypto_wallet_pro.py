"""
生产级数字钱包 - 支持 BTC 和 ETH
使用 bitcoinlib 和 web3.py 专业库
"""
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from decimal import Decimal

# Bitcoin 专业库
from bitcoinlib.wallets import Wallet as BtcWallet
from bitcoinlib.mnemonic import Mnemonic
from bitcoinlib.keys import HDKey

# Ethereum 专业库
from web3 import Web3
from eth_account import Account
from eth_utils import to_checksum_address, from_wei, to_wei


@dataclass
class TransactionRecord:
    """交易记录"""
    timestamp: str
    coin_type: str
    tx_type: str  # 'send' or 'receive'
    amount: str
    address: str
    tx_hash: str
    confirmations: int = 0
    gas_fee: Optional[str] = None


class ProCryptoWallet:
    """生产级加密货币钱包"""
    
    def __init__(self, wallet_name: str = "ProWallet"):
        self.wallet_name = wallet_name
        self.mnemonic: Optional[str] = None
        
        # Bitcoin
        self.btc_wallet: Optional[BtcWallet] = None
        self.btc_address: Optional[str] = None
        
        # Ethereum
        self.eth_account: Optional[Account] = None
        self.eth_address: Optional[str] = None
        self.web3: Optional[Web3] = None
        
        self.transactions: List[TransactionRecord] = []
    
    # ==================== 钱包初始化 ====================
    
    def generate_mnemonic(self, strength: int = 256) -> str:
        """
        生成BIP39助记词
        strength: 128(12词), 160(15词), 192(18词), 224(21词), 256(24词)
        """
        mnemo = Mnemonic()
        words = mnemo.generate(strength=strength)
        self.mnemonic = words
        print(f"✅ 已生成 {len(words.split())} 词助记词")
        return words
    
    def import_from_mnemonic(self, mnemonic: str):
        """从助记词导入钱包"""
        self.mnemonic = mnemonic
        print("✅ 助记词已导入")
    
    # ==================== BTC 钱包功能 ====================
    
    def create_btc_wallet(self, network: str = 'testnet', 
                         address_type: str = 'segwit') -> Dict[str, str]:
        """
        创建BTC钱包
        network: 'bitcoin' (主网) 或 'testnet' (测试网)
        address_type: 'legacy', 'segwit', 'bech32'
        """
        if not self.mnemonic:
            self.generate_mnemonic()
        
        # 创建HD钱包
        wallet_name = f"{self.wallet_name}_btc"
        
        try:
            # 如果钱包已存在，先删除
            existing = BtcWallet(wallet_name)
            existing.delete()
        except:
            pass
        
        # 从助记词创建新钱包
        self.btc_wallet = BtcWallet.create(
            name=wallet_name,
            keys=self.mnemonic,
            network=network,
            witness_type=address_type
        )
        
        # 获取默认地址
        self.btc_address = self.btc_wallet.get_key().address
        
        return {
            "address": self.btc_address,
            "network": network,
            "type": address_type,
            "path": self.btc_wallet.get_key().path
        }
    
    def get_btc_balance(self) -> Dict[str, Decimal]:
        """获取BTC余额（需要网络连接）"""
        if not self.btc_wallet:
            raise ValueError("BTC钱包未初始化")
        
        # 更新钱包（从网络同步）
        self.btc_wallet.scan()
        self.btc_wallet.utxos_update()
        
        balance = self.btc_wallet.balance()
        
        return {
            "confirmed": Decimal(balance) / Decimal(100000000),  # satoshi to BTC
            "unconfirmed": Decimal(self.btc_wallet.balance(as_string=False, include_unconfirmed=True)) / Decimal(100000000)
        }
    
    def send_btc(self, to_address: str, amount: float, fee: Optional[int] = None) -> str:
        """
        发送BTC
        amount: BTC数量
        fee: 交易费（satoshi/byte），None为自动估算
        """
        if not self.btc_wallet:
            raise ValueError("BTC钱包未初始化")
        
        # 将BTC转换为satoshi
        amount_satoshi = int(amount * 100000000)
        
        # 创建并发送交易
        tx = self.btc_wallet.send_to(
            to_address,
            amount_satoshi,
            fee=fee
        )
        
        # 记录交易
        record = TransactionRecord(
            timestamp=datetime.now().isoformat(),
            coin_type="BTC",
            tx_type="send",
            amount=str(amount),
            address=to_address,
            tx_hash=tx.txid,
            confirmations=0
        )
        self.transactions.append(record)
        
        print(f"✅ 已发送 {amount} BTC")
        print(f"   交易ID: {tx.txid}")
        
        return tx.txid
    
    def get_btc_transactions(self, limit: int = 10) -> List[Dict]:
        """获取BTC交易历史"""
        if not self.btc_wallet:
            raise ValueError("BTC钱包未初始化")
        
        transactions = []
        for tx in self.btc_wallet.transactions()[:limit]:
            transactions.append({
                "txid": tx.txid,
                "date": tx.date.isoformat() if tx.date else None,
                "confirmations": tx.confirmations,
                "input_total": float(tx.input_total) / 100000000,
                "output_total": float(tx.output_total) / 100000000,
                "fee": float(tx.fee) / 100000000 if tx.fee else None,
                "status": tx.status
            })
        
        return transactions
    
    def get_new_btc_address(self) -> str:
        """生成新的BTC接收地址"""
        if not self.btc_wallet:
            raise ValueError("BTC钱包未初始化")
        
        new_key = self.btc_wallet.new_key()
        return new_key.address
    
    # ==================== ETH 钱包功能 ====================
    
    def connect_ethereum(self, provider_url: str):
        """
        连接以太坊节点
        provider_url: 如 "https://mainnet.infura.io/v3/YOUR-PROJECT-ID"
                     或 "https://eth-sepolia.g.alchemy.com/v2/YOUR-API-KEY"
        """
        self.web3 = Web3(Web3.HTTPProvider(provider_url))
        
        if self.web3.is_connected():
            print(f"✅ 已连接到以太坊网络")
            print(f"   链ID: {self.web3.eth.chain_id}")
            print(f"   最新块: {self.web3.eth.block_number}")
        else:
            raise ConnectionError("无法连接到以太坊网络")
    
    def create_eth_wallet(self) -> Dict[str, str]:
        """从助记词创建ETH账户"""
        if not self.mnemonic:
            self.generate_mnemonic()
        
        # 从助记词派生以太坊账户
        Account.enable_unaudited_hdwallet_features()
        self.eth_account = Account.from_mnemonic(
            self.mnemonic,
            account_path="m/44'/60'/0'/0/0"  # 标准以太坊路径
        )
        
        self.eth_address = self.eth_account.address
        
        return {
            "address": self.eth_address,
            "path": "m/44'/60'/0'/0/0"
        }
    
    def get_eth_balance(self) -> Dict[str, float]:
        """获取ETH余额"""
        if not self.web3 or not self.eth_address:
            raise ValueError("ETH钱包未初始化或未连接网络")
        
        balance_wei = self.web3.eth.get_balance(self.eth_address)
        balance_eth = float(from_wei(balance_wei, 'ether'))
        
        return {
            "balance": balance_eth,
            "wei": balance_wei
        }
    
    def send_eth(self, to_address: str, amount: float, 
                 gas_price: Optional[int] = None) -> str:
        """
        发送ETH
        amount: ETH数量
        gas_price: Gas价格（wei），None为自动获取
        """
        if not self.web3 or not self.eth_account:
            raise ValueError("ETH钱包未初始化或未连接网络")
        
        # 确保地址格式正确
        to_address = to_checksum_address(to_address)
        
        # 获取nonce
        nonce = self.web3.eth.get_transaction_count(self.eth_address)
        
        # 获取gas价格
        if gas_price is None:
            gas_price = self.web3.eth.gas_price
        
        # 构建交易
        transaction = {
            'nonce': nonce,
            'to': to_address,
            'value': to_wei(amount, 'ether'),
            'gas': 21000,  # 标准转账gas限制
            'gasPrice': gas_price,
            'chainId': self.web3.eth.chain_id
        }
        
        # 签名交易
        signed_txn = self.eth_account.sign_transaction(transaction)
        
        # 发送交易
        tx_hash = self.web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        tx_hash_hex = tx_hash.hex()
        
        # 记录交易
        gas_fee = str(float(from_wei(21000 * gas_price, 'ether')))
        record = TransactionRecord(
            timestamp=datetime.now().isoformat(),
            coin_type="ETH",
            tx_type="send",
            amount=str(amount),
            address=to_address,
            tx_hash=tx_hash_hex,
            gas_fee=gas_fee
        )
        self.transactions.append(record)
        
        print(f"✅ 已发送 {amount} ETH")
        print(f"   交易哈希: {tx_hash_hex}")
        print(f"   Gas费: {gas_fee} ETH")
        
        return tx_hash_hex
    
    def wait_for_transaction(self, tx_hash: str, timeout: int = 120) -> Dict:
        """等待交易确认"""
        if not self.web3:
            raise ValueError("未连接网络")
        
        print(f"⏳ 等待交易确认: {tx_hash}")
        receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
        
        status = "成功" if receipt['status'] == 1 else "失败"
        print(f"✅ 交易{status}")
        
        return {
            "status": receipt['status'],
            "block_number": receipt['blockNumber'],
            "gas_used": receipt['gasUsed'],
            "confirmations": self.web3.eth.block_number - receipt['blockNumber']
        }
    
    def estimate_gas_price(self) -> Dict[str, float]:
        """估算当前Gas价格"""
        if not self.web3:
            raise ValueError("未连接网络")
        
        gas_price_wei = self.web3.eth.gas_price
        
        return {
            "wei": gas_price_wei,
            "gwei": float(from_wei(gas_price_wei, 'gwei')),
            "eth": float(from_wei(gas_price_wei, 'ether'))
        }
    
    # ==================== ERC20 代币支持 ====================
    
    # 常用代币合约地址
    TOKEN_ADDRESSES = {
        'mainnet': {
            'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
            'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
            'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
            'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599',
        },
        'sepolia': {
            'USDT': '0x7169D38820dfd117C3FA1f22a697dBA58d90BA06',  # 示例地址
            'USDC': '0x94a9D9AC8a22534E3FaCa9F4e7F2E2cf85d5E4C8',  # 示例地址
        }
    }
    
    # 代币小数位
    TOKEN_DECIMALS = {
        'USDT': 6,
        'USDC': 6,
        'DAI': 18,
        'WBTC': 8,
    }
    
    def get_erc20_balance(self, token_address: str, decimals: int = 18) -> float:
        """获取ERC20代币余额"""
        if not self.web3 or not self.eth_address:
            raise ValueError("ETH钱包未初始化")
        
        # ERC20 balanceOf ABI
        abi = [{"constant": True, "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf", "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"}]
        
        token_address = to_checksum_address(token_address)
        contract = self.web3.eth.contract(address=token_address, abi=abi)
        
        balance = contract.functions.balanceOf(self.eth_address).call()
        return balance / (10 ** decimals)
    
    def get_usdt_balance(self) -> float:
        """快捷方法：获取USDT余额"""
        if not self.web3:
            raise ValueError("未连接以太坊网络")
        
        chain_id = self.web3.eth.chain_id
        
        # 根据链ID选择正确的合约地址
        if chain_id == 1:  # 主网
            usdt_address = self.TOKEN_ADDRESSES['mainnet']['USDT']
        elif chain_id == 11155111:  # Sepolia测试网
            usdt_address = self.TOKEN_ADDRESSES['sepolia']['USDT']
        else:
            raise ValueError(f"不支持的网络，链ID: {chain_id}")
        
        return self.get_erc20_balance(usdt_address, self.TOKEN_DECIMALS['USDT'])
    
    def send_erc20(self, token_address: str, to_address: str, 
                   amount: float, decimals: int = 18,
                   gas_limit: int = 100000) -> str:
        """
        发送ERC20代币
        token_address: 代币合约地址
        to_address: 接收地址
        amount: 代币数量
        decimals    
                    # 尝试查询USDT余额
                    try:
                        usdt_balance = self.get_usdt_balance()
                        print(f"   USDT: {usdt_balance:.2f} USDT")
                    except:
                        pass
                : 代币小数位
        gas_limit: Gas限制
        """
        if not self.web3 or not self.eth_account:
            raise ValueError("ETH钱包未初始化或未连接网络")
        
        # ERC20 transfer ABI
        abi = [
            {
                "constant": False,
                "inputs": [
                    {"name": "_to", "type": "address"},
                    {"name": "_value", "type": "uint256"}
                ],
                "name": "transfer",
                "outputs": [{"name": "", "type": "bool"}],
                "type": "function"
            }
        ]
        
        token_address = to_checksum_address(token_address)
        to_address = to_checksum_address(to_address)
        
        contract = self.web3.eth.contract(address=token_address, abi=abi)
        
        # 转换金额
        amount_in_units = int(amount * (10 ** decimals))
        
        # 获取nonce和gas价格
        nonce = self.web3.eth.get_transaction_count(self.eth_address)
        gas_price = self.web3.eth.gas_price
        
        # 构建交易
        transaction = contract.functions.transfer(
            to_address,
            amount_in_units
        ).build_transaction({
            'from': self.eth_address,
            'nonce': nonce,
            'gas': gas_limit,
            'gasPrice': gas_price,
            'chainId': self.web3.eth.chain_id
        })
        
        # 签名交易
        signed_txn = self.eth_account.sign_transaction(transaction)
        
        # 发送交易
        tx_hash = self.web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        tx_hash_hex = tx_hash.hex()
        
        # 计算gas费
        gas_fee = str(float(from_wei(gas_limit * gas_price, 'ether')))
        
        # 记录交易
        record = TransactionRecord(
            timestamp=datetime.now().isoformat(),
            coin_type="ERC20",
            tx_type="send",
            amount=str(amount),
            address=to_address,
            tx_hash=tx_hash_hex,
            gas_fee=gas_fee
        )
        self.transactions.append(record)
        
        print(f"✅ 已发送 {amount} 代币")
        print(f"   交易哈希: {tx_hash_hex}")
        print(f"   Gas费: {gas_fee} ETH")
        
        return tx_hash_hex
    
    def send_usdt(self, to_address: str, amount: float) -> str:
        """快捷方法：发送USDT"""
        if not self.web3:
            raise ValueError("未连接以太坊网络")
        
        chain_id = self.web3.eth.chain_id
        
        # 根据链ID选择正确的合约地址
        if chain_id == 1:  # 主网
            usdt_address = self.TOKEN_ADDRESSES['mainnet']['USDT']
        elif chain_id == 11155111:  # Sepolia测试网
            usdt_address = self.TOKEN_ADDRESSES['sepolia']['USDT']
        else:
            raise ValueError(f"不支持的网络，链ID: {chain_id}")
        
        print(f"💸 发送 USDT...")
        return self.send_erc20(
            token_address=usdt_address,
            to_address=to_address,
            amount=amount,
            decimals=self.TOKEN_DECIMALS['USDT'],
            gas_limit=100000  # USDT通常需要更多gas
        )
    
    # ==================== 钱包管理 ====================
    
    def export_wallet(self, filename: str, include_private: bool = False):
        """导出钱包信息"""
        wallet_data = {
            "wallet_name": self.wallet_name,
            "btc_address": self.btc_address,
            "eth_address": self.eth_address,
            "transactions": [asdict(tx) for tx in self.transactions],
            "export_time": datetime.now().isoformat()
        }
        
        if include_private:
            wallet_data["mnemonic"] = self.mnemonic
            print("⚠️  警告: 导出文件包含助记词，请妥善保管！")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(wallet_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 钱包已导出到 {filename}")
    
    def display_wallet_info(self):
        """显示钱包完整信息"""
        print("\n" + "="*70)
        print(f"💼 钱包名称: {self.wallet_name}")
        print("="*70)
        
        if self.mnemonic:
            words = self.mnemonic.split()
            print(f"\n🔑 助记词 ({len(words)}词): {words[0]} {words[1]} ... {words[-1]}")
        
        if self.btc_address:
            print(f"\n🟡 BTC 地址: {self.btc_address}")
            if self.btc_wallet:
                try:
                    balance = self.get_btc_balance()
                    print(f"   余额: {balance['confirmed']} BTC (已确认)")
                    print(f"        {balance['unconfirmed']} BTC (未确认)")
                except:
                    print("   余额: [需要网络连接]")
        
        if self.eth_address:
            print(f"\n🔷 ETH 地址: {self.eth_address}")
            if self.web3 and self.web3.is_connected():
                try:
                    balance = self.get_eth_balance()
                    print(f"   余额: {balance['balance']:.6f} ETH")
                except:
                    print("   余额: [查询失败]")
            else:
                print("   余额: [需要网络连接]")
        
        print("\n" + "="*70)


def main():
    """演示生产级钱包功能"""
    print("🚀 生产级加密货币钱包")
    print("="*70)
    
    # 创建钱包
    wallet = ProCryptoWallet("我的专业钱包")
    
    # 生成助记词
    print("\n📝 生成助记词...")
    mnemonic = wallet.generate_mnemonic(strength=128)  # 12词助记词
    print(f"助记词: {mnemonic}")
    print("⚠️  请务必安全保存助记词，这是恢复钱包的唯一方式！")
    
    # 创建BTC钱包（测试网）
    print("\n🟡 创建BTC钱包...")
    btc_info = wallet.create_btc_wallet(network='testnet', address_type='segwit')
    print(f"地址: {btc_info['address']}")
    print(f"类型: {btc_info['type']}")
    print(f"路径: {btc_info['path']}")
    
    # 创建ETH钱包
    print("\n🔷 创建ETH钱包...")
    eth_info = wallet.create_eth_wallet()
    print(f"地址: {eth_info['address']}")
    print(f"路径: {eth_info['path']}")
    
    # 连接以太坊网络（需要配置）
    print("\n🌐 连接以太坊网络...")
    try:
        # 使用公共端点（限制较多，建议使用Infura或Alchemy）
        wallet.connect_ethereum("https://eth-sepolia.public.blastapi.io")
        
        # 获取Gas价格
        gas_info = wallet.estimate_gas_price()
        print(f"当前Gas价格: {gas_info['gwei']:.2f} Gwei")
        
    except Exception as e:
        print(f"⚠️  网络连接失败: {e}")
        print("提示: 请配置Infura或Alchemy API密钥")
    
    # 显示钱包信息
    wallet.display_wallet_info()
    
    # 导出钱包（不含私钥）
    print("\n💾 导出钱包...")
    wallet.export_wallet("wallet_pro_backup.json", include_private=False)
    
    print("\n" + "="*70)
    print("📚 使用提示:")
    print("   1. 妥善保管助记词")
    print("   2. 在测试网上测试所有功能")
    print("   3. 配置可靠的节点服务（Infura/Alchemy）")
    print("   4. 发送真实交易前再三确认")
    print("="*70)


if __name__ == "__main__":
    main()
