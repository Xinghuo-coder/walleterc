"""
USDT 钱包使用示例
展示如何存储和操作 USDT
"""
from crypto_wallet_pro import ProCryptoWallet
import config  # 需要先配置 config.py

def usdt_demo():
    """USDT钱包演示"""
    print("💵 USDT 钱包演示")
    print("="*70)
    
    # 1. 创建钱包
    wallet = ProCryptoWallet("USDT钱包")
    
    # 2. 生成助记词或导入现有助记词
    # 新钱包
    mnemonic = wallet.generate_mnemonic(strength=128)
    print(f"\n助记词: {mnemonic}")
    
    # 或者导入现有钱包
    # wallet.import_from_mnemonic("your existing mnemonic words here")
    
    # 3. 创建ETH账户（USDT运行在以太坊上）
    print("\n📝 创建以太坊账户...")
    eth_info = wallet.create_eth_wallet()
    print(f"地址: {eth_info['address']}")
    
    # 4. 连接以太坊网络
    print("\n🌐 连接以太坊网络...")
    try:
        # 测试网（免费测试）
        wallet.connect_ethereum(config.INFURA_SEPOLIA)
        # 或主网（真实USDT）
        # wallet.connect_ethereum(config.INFURA_MAINNET)
        
        print("✅ 网络连接成功")
        
        # 5. 查询ETH余额（需要ETH支付gas费）
        print("\n💰 查询余额...")
        eth_balance = wallet.get_eth_balance()
        print(f"ETH余额: {eth_balance['balance']:.6f} ETH")
        
        # 6. 查询USDT余额
        usdt_balance = wallet.get_usdt_balance()
        print(f"USDT余额: {usdt_balance:.2f} USDT")
        
        # 7. 发送USDT（需要先有USDT和ETH）
        if usdt_balance > 0 and eth_balance['balance'] > 0:
            print("\n💸 发送USDT示例...")
            # 取消注释以下代码来实际发送
            # tx_hash = wallet.send_usdt(
            #     to_address="0x接收地址",
            #     amount=10.0  # 发送10 USDT
            # )
            # print(f"交易哈希: {tx_hash}")
            # 
            # # 等待确认
            # receipt = wallet.wait_for_transaction(tx_hash)
            # print(f"✅ 交易已确认")
            print("（演示模式，未实际发送）")
        else:
            print("\n⚠️  提示:")
            print("   - 需要ETH支付gas费")
            print("   - 需要USDT才能发送")
            
            if eth_balance['balance'] == 0:
                print(f"\n📍 获取测试ETH:")
                print(f"   访问: https://sepoliafaucet.com/")
                print(f"   输入你的地址: {eth_info['address']}")
            
            print(f"\n📍 获取测试USDT:")
            print(f"   1. 先获取测试ETH")
            print(f"   2. 在Uniswap测试网兑换USDT")
        
        # 8. 显示完整钱包信息
        wallet.display_wallet_info()
        
        # 9. 导出钱包（安全备份）
        wallet.export_wallet("usdt_wallet_backup.json", include_private=False)
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        print("\n💡 提示:")
        print("   1. 确保已配置 config.py")
        print("   2. 填入有效的 Infura 或 Alchemy API密钥")
        print("   3. 检查网络连接")


def check_usdt_balance_only():
    """仅查询USDT余额（无需助记词）"""
    print("🔍 查询USDT余额")
    print("="*70)
    
    from web3 import Web3
    import config
    
    # 连接网络
    web3 = Web3(Web3.HTTPProvider(config.INFURA_MAINNET))
    
    if not web3.is_connected():
        print("❌ 网络连接失败")
        return
    
    # USDT合约地址（主网）
    usdt_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
    
    # 要查询的地址
    address = input("输入以太坊地址: ").strip()
    
    # ERC20 balanceOf ABI
    abi = [{"constant": True, "inputs": [{"name": "_owner", "type": "address"}],
            "name": "balanceOf", "outputs": [{"name": "balance", "type": "uint256"}],
            "type": "function"}]
    
    contract = web3.eth.contract(address=usdt_address, abi=abi)
    balance = contract.functions.balanceOf(address).call()
    
    # USDT使用6位小数
    usdt_balance = balance / 1e6
    
    print(f"\n💰 USDT余额: {usdt_balance:.2f} USDT")
    print(f"   地址: {address}")


def multi_token_balance():
    """查询多种代币余额"""
    print("🪙 多代币余额查询")
    print("="*70)
    
    wallet = ProCryptoWallet("多代币钱包")
    
    # 导入或创建钱包
    mnemonic = input("输入助记词（留空创建新钱包）: ").strip()
    if mnemonic:
        wallet.import_from_mnemonic(mnemonic)
    else:
        mnemonic = wallet.generate_mnemonic()
        print(f"新助记词: {mnemonic}")
    
    wallet.create_eth_wallet()
    
    try:
        wallet.connect_ethereum(config.INFURA_MAINNET)
        
        print(f"\n📊 余额汇总:")
        print("-"*70)
        
        # ETH
        eth_balance = wallet.get_eth_balance()
        print(f"ETH:  {eth_balance['balance']:.6f}")
        
        # USDT
        try:
            usdt_balance = wallet.get_usdt_balance()
            print(f"USDT: {usdt_balance:.2f}")
        except Exception as e:
            print(f"USDT: 查询失败 ({e})")
        
        # 其他代币
        tokens = {
            'USDC': (wallet.TOKEN_ADDRESSES['mainnet']['USDC'], 6),
            'DAI': (wallet.TOKEN_ADDRESSES['mainnet']['DAI'], 18),
            'WBTC': (wallet.TOKEN_ADDRESSES['mainnet']['WBTC'], 8),
        }
        
        for token_name, (token_addr, decimals) in tokens.items():
            try:
                balance = wallet.get_erc20_balance(token_addr, decimals)
                print(f"{token_name}: {balance:.6f}")
            except:
                print(f"{token_name}: 查询失败")
        
        print("-"*70)
        
    except Exception as e:
        print(f"❌ 错误: {e}")


if __name__ == "__main__":
    import sys
    
    print("选择功能:")
    print("1. USDT钱包完整演示")
    print("2. 仅查询USDT余额（无需助记词）")
    print("3. 查询多种代币余额")
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == "1":
        usdt_demo()
    elif choice == "2":
        check_usdt_balance_only()
    elif choice == "3":
        multi_token_balance()
    else:
        print("无效选择")
