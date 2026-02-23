# 🚀 生产级钱包使用指南

## 📋 目录
- [快速开始](#快速开始)
- [网络配置](#网络配置)
- [基础功能](#基础功能)
- [高级功能](#高级功能)
- [安全最佳实践](#安全最佳实践)
- [常见问题](#常见问题)

---

## 🎯 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
# 复制配置文件
cp config_example.py config.py

# 编辑 config.py，填入你的 API 密钥
nano config.py
```

### 3. 获取免费API密钥

#### Infura (推荐新手)
1. 访问 https://infura.io/register
2. 注册账号
3. 创建新项目
4. 复制 Project ID

#### Alchemy (功能更强大)
1. 访问 https://dashboard.alchemy.com/signup
2. 注册账号
3. 创建新应用
4. 复制 API Key

---

## 🌐 网络配置

### 测试网 vs 主网

| 网络类型 | 用途 | 优点 | 缺点 |
|---------|------|------|------|
| **测试网** | 开发测试 | 免费测试币 | 无真实价值 |
| **主网** | 生产环境 | 真实交易 | 需真实资金 |

### 以太坊测试网水龙头

获取免费测试 ETH：
- Sepolia: https://sepoliafaucet.com/
- Goerli: https://goerlifaucet.com/

### 比特币测试网水龙头

获取免费测试 BTC：
- https://testnet-faucet.mempool.co/
- https://bitcoinfaucet.uo1.net/

---

## 💼 基础功能

### 创建新钱包

```python
from crypto_wallet_pro import ProCryptoWallet

# 创建钱包
wallet = ProCryptoWallet("我的钱包")

# 生成助记词（12词或24词）
mnemonic = wallet.generate_mnemonic(strength=128)  # 12词
# mnemonic = wallet.generate_mnemonic(strength=256)  # 24词

print(f"助记词: {mnemonic}")
print("⚠️ 请务必安全保存助记词！")
```

### 恢复已有钱包

```python
# 从助记词恢复
mnemonic = "your twelve word mnemonic phrase goes here safely stored backup"
wallet.import_from_mnemonic(mnemonic)
```

### 创建BTC钱包

```python
# 测试网（推荐开发时使用）
btc_info = wallet.create_btc_wallet(
    network='testnet',
    address_type='segwit'  # 'legacy', 'segwit', 'bech32'
)

# 主网（谨慎使用）
btc_info = wallet.create_btc_wallet(
    network='bitcoin',
    address_type='bech32'  # 推荐，手续费更低
)

print(f"BTC地址: {btc_info['address']}")
```

### 创建ETH钱包

```python
import config

# 连接网络
wallet.connect_ethereum(config.INFURA_SEPOLIA)  # 测试网

# 创建账户
eth_info = wallet.create_eth_wallet()
print(f"ETH地址: {eth_info['address']}")
```

### 查询余额

```python
# BTC余额
btc_balance = wallet.get_btc_balance()
print(f"BTC余额: {btc_balance['confirmed']} BTC")

# ETH余额
eth_balance = wallet.get_eth_balance()
print(f"ETH余额: {eth_balance['balance']} ETH")
```

### 发送交易

```python
# 发送BTC
tx_hash = wallet.send_btc(
    to_address="tb1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh",
    amount=0.001,  # BTC
    fee=None  # 自动估算手续费
)

# 发送ETH
tx_hash = wallet.send_eth(
    to_address="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    amount=0.01,  # ETH
    gas_price=None  # 自动获取gas价格
)

# 等待确认
receipt = wallet.wait_for_transaction(tx_hash)
print(f"确认数: {receipt['confirmations']}")
```

---

## 🔧 高级功能

### HD钱包 - 多地址管理

```python
# 生成新的接收地址
new_address1 = wallet.get_new_btc_address()
new_address2 = wallet.get_new_btc_address()
new_address3 = wallet.get_new_btc_address()

print("可以为每笔交易使用不同地址，提高隐私性")
```

### ERC20代币操作

```python
# 查询USDT余额（示例）
usdt_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
usdt_balance = wallet.get_erc20_balance(
    token_address=usdt_address,
    decimals=6  # USDT使用6位小数
)
print(f"USDT余额: {usdt_balance}")

# 常见代币的decimals:
# USDT: 6
# USDC: 6
# DAI: 18
# WBTC: 8
```

### Gas价格估算

```python
gas_info = wallet.estimate_gas_price()
print(f"当前Gas价格: {gas_info['gwei']:.2f} Gwei")

# 估算交易成本
transfer_cost = gas_info['gwei'] * 21000 / 1e9  # ETH
print(f"预计转账成本: {transfer_cost:.6f} ETH")
```

### 交易历史查询

```python
# BTC交易历史
btc_txs = wallet.get_btc_transactions(limit=10)
for tx in btc_txs:
    print(f"交易: {tx['txid']}")
    print(f"确认数: {tx['confirmations']}")
    print(f"金额: {tx['output_total']} BTC")
```

### 钱包导出与备份

```python
# 导出（不含私钥）
wallet.export_wallet("wallet_backup.json", include_private=False)

# 导出（含私钥）- 仅用于安全存储
wallet.export_wallet("wallet_full_backup.json", include_private=True)
```

---

## 🔒 安全最佳实践

### 1. 助记词安全

```python
# ✅ 正确做法
# - 手写在纸上，存放在安全的地方
# - 使用金属助记词板
# - 分散存储（不同地点）
# - 永不截图、不发送给任何人

# ❌ 错误做法
# - 存储在电脑文件中
# - 发送到云端
# - 拍照保存
# - 分享给他人
```

### 2. 测试后再上主网

```python
# 开发流程
# 1. 测试网开发
wallet_test = ProCryptoWallet("测试钱包")
wallet_test.create_btc_wallet(network='testnet')

# 2. 充分测试所有功能
# 3. 代码审查
# 4. 小额测试主网
# 5. 正式使用
```

### 3. 交易前确认

```python
def safe_send_eth(wallet, to_address, amount):
    """安全发送函数"""
    # 1. 验证地址
    if not to_address.startswith('0x') or len(to_address) != 42:
        raise ValueError("无效的以太坊地址")
    
    # 2. 检查余额
    balance = wallet.get_eth_balance()['balance']
    if balance < amount:
        raise ValueError("余额不足")
    
    # 3. 估算gas费
    gas_info = wallet.estimate_gas_price()
    gas_cost = gas_info['gwei'] * 21000 / 1e9
    
    # 4. 确认信息
    print(f"发送: {amount} ETH")
    print(f"到: {to_address}")
    print(f"Gas费: {gas_cost:.6f} ETH")
    print(f"总计: {amount + gas_cost:.6f} ETH")
    
    confirm = input("确认发送? (yes/no): ")
    if confirm.lower() != 'yes':
        print("已取消")
        return
    
    # 5. 发送交易
    return wallet.send_eth(to_address, amount)
```

### 4. 私钥管理

```python
# 使用环境变量
import os

# 设置环境变量
os.environ['WALLET_MNEMONIC'] = 'your mnemonic here'

# 从环境变量读取
mnemonic = os.getenv('WALLET_MNEMONIC')
wallet.import_from_mnemonic(mnemonic)

# 永不硬编码私钥！
```

### 5. 网络安全

```python
# ✅ 使用可信的RPC端点
# - Infura
# - Alchemy
# - 自己的节点

# ❌ 避免使用不明来源的公共端点
```

---

## ❓ 常见问题

### Q1: 助记词丢失了怎么办？
**A:** 无法恢复。助记词是唯一恢复方式，丢失意味着永久失去钱包访问权限。

### Q2: 可以更改助记词吗？
**A:** 不能。助记词与钱包绑定，需要创建新钱包并转移资产。

### Q3: Gas费太高怎么办？
**A:** 
- 选择Gas价格低的时间（查看 https://etherscan.io/gastracker）
- 使用Layer 2方案（Polygon、Arbitrum等）
- 批量处理交易

### Q4: 测试网水龙头不给币？
**A:**
- 确保地址格式正确
- 等待一段时间后重试
- 尝试其他水龙头
- 加入Discord社区请求测试币

### Q5: 交易一直pending？
**A:**
- Gas价格可能设置过低
- 网络拥堵
- 可以尝试加速交易（增加gas价格）

### Q6: 如何验证地址正确性？
**A:**
```python
from eth_utils import is_address, to_checksum_address

# 验证以太坊地址
address = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
if is_address(address):
    # 转换为校验和格式
    checksum_addr = to_checksum_address(address)
    print(f"有效地址: {checksum_addr}")
```

---

## 📚 参考资源

### 官方文档
- **bitcoinlib**: https://bitcoinlib.readthedocs.io/
- **web3.py**: https://web3py.readthedocs.io/
- **eth-account**: https://eth-account.readthedocs.io/

### 区块链浏览器
- **以太坊主网**: https://etherscan.io/
- **以太坊测试网**: https://sepolia.etherscan.io/
- **比特币主网**: https://mempool.space/
- **比特币测试网**: https://mempool.space/testnet

### 学习资源
- **以太坊开发**: https://ethereum.org/developers
- **比特币开发**: https://developer.bitcoin.org/
- **加密货币安全**: https://cryptoconsortium.org/

---

## 🆘 获取帮助

遇到问题？
1. 查看本文档
2. 阅读官方文档
3. 搜索GitHub Issues
4. 加入开发者社区

---

**⚠️ 免责声明**

本软件仅供教育和研究用途。使用本软件处理真实资产时：
- 自行承担所有风险
- 充分理解加密货币原理
- 在测试网充分测试
- 考虑聘请专业审计
- 遵守当地法律法规
