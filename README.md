# 🪙 加密货币钱包 - BTC & ETH & USDT

一个功能完整的Python数字钱包，支持比特币（BTC）、以太坊（ETH）和USDT等代币。

## ✨ 特性

### 演示版 ([crypto_wallet.py](crypto_wallet.py))
- 基础BTC/ETH地址生成
- 余额管理和模拟交易
- 交易历史记录
- 适合学习区块链原理

### 🚀 生产级版本 ([crypto_wallet_pro.py](crypto_wallet_pro.py))
- ✅ BIP39助记词（12/24词）
- ✅ HD钱包（分层确定性）
- ✅ 多种BTC地址格式（Legacy/SegWit/Bech32）
- ✅ 真实链上交易
- ✅ ETH & ERC20代币支持（USDT/USDC/DAI等）
- ✅ Gas费自动估算
- ✅ 交易确认追踪

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 基本使用

```python
from crypto_wallet import CryptoWallet

# 创建钱包
wallet = CryptoWallet("我的钱包")

# 生成BTC地址
btc_wallet = wallet.generate_btc_wallet()
print(f"BTC地址: {btc_wallet['address']}")

# 生成ETH地址
eth_wallet = wallet.generate_eth_wallet()
print(f"ETH地址: {eth_wallet['address']}")

# 添加资金（模拟接收）
wallet.add_funds("BTC", 0.5, "外部地址")
wallet.add_funds("ETH", 2.0, "外部地址")

# 查看余额
print(f"BTC余额: {wallet.get_balance('BTC')}")
print(f"ETH余额: {wallet.get_balance('ETH')}")

# 发送资金
wallet.send_funds("BTC", 0.1, "目标BTC地址")
wallet.send_funds("ETH", 0.5, "目标ETH地址")

# 查看交易历史
history = wallet.get_transaction_history()
for tx in history:
    print(tx)

# 导出钱包
wallet.export_wallet("my_wallet.json")

# 显示钱包信息
wallet.display_wallet_info()
```

### 运行演示

```bash
python crypto_wallet.py
```

## 主要类和方法

### CryptoWallet类

- `__init__(wallet_name)` - 初始化钱包
- `generate_btc_wallet()` - 生成BTC钱包地址和私钥
- `generate_eth_wallet()` - 生成ETH钱包地址和私钥
- `get_balance(coin_type)` - 获取指定币种余额
- `add_funds(coin_type, amount, from_address)` - 添加资金（接收）
- `send_funds(coin_type, amount, to_address)` - 发送资金
- `get_transaction_history(coin_type=None)` - 获取交易历史
- `export_wallet(filename)` - 导出钱包到JSON文件
- `import_wallet(filename)` - 从JSON文件导入钱包
- `display_wallet_info()` - 显示钱包信息

## 安全提示

⚠️ **重要安全注意事项：**

1. **仅供学习使用**：此钱包是简化版本，用于演示和学习目的
2. **私钥安全**：永远不要在生产环境中明文存储私钥
3. **备份**：妥善保管钱包备份文件，丢失私钥意味着永久失去资产
4. **测试网络**：在使用真实资金前，请先在测试网络上测试
5. **生产环境**：如需生产级钱包，请使用成熟的库如：
   - BTC: `bitcoinlib`, `bit`
   - ETH: `web3.py`, `eth-account`

## 技术栈

- Python 3.7+
- ecdsa - 椭圆曲线数字签名
- eth-keys - 以太坊密钥管理
- eth-utils - 以太坊工具函数

## 项目结构

```
wallet/
├── crypto_wallet.py      # 主钱包实现
├── requirements.txt      # 依赖包
├── README.md            # 项目文档
└── wallet_backup.json   # 钱包备份文件（运行后生成）
```

## 示例输出

```
🚀 欢迎使用加密货币钱包
============================================================

📝 生成BTC钱包...
BTC地址: 1a3f2b4c5d6e7f8...
私钥: 3a4b5c6d7e8f9a0... (已截断)

📝 生成ETH钱包...
ETH地址: 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb
私钥: 1a2b3c4d5e6f7a8... (已截断)

============================================================
💼 钱包名称: 我的数字钱包
============================================================

🟡 BTC 地址: 1a3f2b4c5d6e7f8...
   余额: 0.5 BTC

🔷 ETH 地址: 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb
   余额: 2.0 ETH

============================================================
```

## 贡献

欢迎提交问题和改进建议！

## 许可证

MIT License
