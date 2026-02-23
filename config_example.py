"""
配置文件示例
复制此文件为 config.py 并填入你的API密钥
"""

# ==================== 以太坊节点配置 ====================

# Infura (推荐)
# 注册地址: https://infura.io/
INFURA_PROJECT_ID = "YOUR_INFURA_PROJECT_ID"
INFURA_MAINNET = f"https://mainnet.infura.io/v3/{INFURA_PROJECT_ID}"
INFURA_SEPOLIA = f"https://sepolia.infura.io/v3/{INFURA_PROJECT_ID}"  # 测试网

# Alchemy (推荐)
# 注册地址: https://www.alchemy.com/
ALCHEMY_API_KEY = "YOUR_ALCHEMY_API_KEY"
ALCHEMY_MAINNET = f"https://eth-mainnet.g.alchemy.com/v2/{ALCHEMY_API_KEY}"
ALCHEMY_SEPOLIA = f"https://eth-sepolia.g.alchemy.com/v2/{ALCHEMY_API_KEY}"  # 测试网

# 公共端点 (不稳定，有速率限制)
PUBLIC_SEPOLIA = "https://eth-sepolia.public.blastapi.io"
PUBLIC_MAINNET = "https://eth.public-rpc.com"

# ==================== 比特币网络配置 ====================

# 网络选择
BTC_NETWORK = 'testnet'  # 'bitcoin' 主网 或 'testnet' 测试网

# 地址类型
BTC_ADDRESS_TYPE = 'segwit'  # 'legacy', 'segwit', 'bech32'

# ==================== 推荐配置 ====================

# 开发/测试环境
DEVELOPMENT_CONFIG = {
    'eth_provider': INFURA_SEPOLIA,  # 或 ALCHEMY_SEPOLIA
    'btc_network': 'testnet',
    'btc_address_type': 'segwit'
}

# 生产环境
PRODUCTION_CONFIG = {
    'eth_provider': INFURA_MAINNET,  # 或 ALCHEMY_MAINNET
    'btc_network': 'bitcoin',
    'btc_address_type': 'bech32'  # 最新格式，手续费更低
}

# ==================== 安全提示 ====================
"""
⚠️ 重要安全事项:

1. 永远不要将 config.py 提交到 Git 仓库
2. 使用环境变量存储敏感信息
3. 定期轮换 API 密钥
4. 限制 API 密钥的访问权限
5. 监控 API 使用情况
6. 在测试网充分测试后再使用主网

获取免费API密钥:
- Infura: https://infura.io/register
- Alchemy: https://dashboard.alchemy.com/signup
"""
