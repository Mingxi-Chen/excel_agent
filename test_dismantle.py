#!/usr/bin/env python
"""
dismantle_excel.py 测试脚本
使用前请确保：
1. 已激活虚拟环境: source venv/bin/activate
2. 已设置环境变量: export OPENAI_API_KEY="your-key"
"""
import os
import sys
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_dismantle.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def check_environment():
    """检查运行环境"""
    print("=" * 60)
    print("🔍 检查运行环境...")
    print("=" * 60)
    
    # 检查API Key
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key:
        print(f"✅ OPENAI_API_KEY: {api_key[:10]}...")
    else:
        print("❌ OPENAI_API_KEY 未设置")
        print("   请运行: export OPENAI_API_KEY='your-api-key'")
        return False
    
    # 检查依赖
    try:
        import openpyxl
        import pandas
        import openai
        print(f"✅ openpyxl: {openpyxl.__version__}")
        print(f"✅ pandas: {pandas.__version__}")
        print(f"✅ openai: {openai.__version__}")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("   请运行: pip install -r requirements.txt")
        return False
    
    # 检查输入目录
    original_dir = 'backend/files/original'
    if os.path.exists(original_dir):
        files = [f for f in os.listdir(original_dir) if f.endswith('.xlsx')]
        print(f"✅ 找到 {len(files)} 个Excel文件:")
        for f in files:
            print(f"   - {f}")
    else:
        print(f"❌ 目录不存在: {original_dir}")
        return False
    
    # 检查输出目录
    processed_dir = 'backend/files/processed'
    if not os.path.exists(processed_dir):
        os.makedirs(processed_dir)
        print(f"✅ 创建输出目录: {processed_dir}")
    else:
        print(f"✅ 输出目录存在: {processed_dir}")
    
    print("=" * 60)
    print("✅ 环境检查通过！")
    print("=" * 60)
    return True


def test_single_file():
    """测试单个文件"""
    from backend.preprocess.dismantle_excel import main_unmerge_file
    
    print("\n" + "=" * 60)
    print("🧪 测试1: 单文件处理")
    print("=" * 60)
    
    input_file = 'backend/files/original/公共预算支出增长统计.xlsx'
    output_file = 'backend/files/processed/test_single_output.xlsx'
    
    if not os.path.exists(input_file):
        print(f"⚠️  测试文件不存在: {input_file}")
        input_file = None
        # 尝试找第一个xlsx文件
        for f in os.listdir('backend/files/original'):
            if f.endswith('.xlsx'):
                input_file = os.path.join('backend/files/original', f)
                break
        
        if not input_file:
            print("❌ 没有找到可测试的Excel文件")
            return False
    
    print(f"📂 输入文件: {input_file}")
    print(f"📂 输出文件: {output_file}")
    print(f"⏳ 开始处理...")
    
    try:
        result = main_unmerge_file(input_file, output_file)
        
        if result and os.path.exists(result):
            file_size = os.path.getsize(result) / 1024  # KB
            print(f"✅ 处理成功！")
            print(f"   输出文件: {result}")
            print(f"   文件大小: {file_size:.2f} KB")
            
            # 读取并展示结果
            import pandas as pd
            df_dict = pd.read_excel(result, sheet_name=None)
            print(f"   Sheet数量: {len(df_dict)}")
            for sheet_name, df in df_dict.items():
                print(f"   - {sheet_name}: {len(df)} 行 × {len(df.columns)} 列")
            
            return True
        else:
            print(f"❌ 处理失败")
            return False
            
    except Exception as e:
        print(f"❌ 处理出错: {e}")
        logger.error(f"Error processing file: {e}", exc_info=True)
        return False


def test_batch_processing():
    """测试批量处理"""
    import glob
    from backend.preprocess.dismantle_excel import main_unmerge_file
    
    print("\n" + "=" * 60)
    print("🧪 测试2: 批量处理")
    print("=" * 60)
    
    original_folder = 'backend/files/original'
    processed_folder = 'backend/files/processed'
    
    files = glob.glob(os.path.join(original_folder, '*.xlsx'))
    print(f"📂 找到 {len(files)} 个文件")
    
    if len(files) == 0:
        print("⚠️  没有找到Excel文件")
        return False
    
    success_count = 0
    failed_count = 0
    
    for input_file in files:
        file_name = os.path.basename(input_file)
        output_file = os.path.join(
            processed_folder,
            file_name.replace('.xlsx', '_batch_output.xlsx')
        )
        
        print(f"\n⏳ 处理: {file_name}")
        
        try:
            result = main_unmerge_file(input_file, output_file)
            if result:
                print(f"   ✅ 成功: {os.path.basename(result)}")
                success_count += 1
            else:
                print(f"   ❌ 失败")
                failed_count += 1
        except Exception as e:
            print(f"   ❌ 错误: {e}")
            failed_count += 1
            logger.error(f"Error processing {file_name}: {e}", exc_info=True)
    
    print("\n" + "=" * 60)
    print(f"📊 批量处理结果:")
    print(f"   ✅ 成功: {success_count}")
    print(f"   ❌ 失败: {failed_count}")
    print(f"   📈 成功率: {success_count}/{len(files)} ({success_count/len(files)*100:.1f}%)")
    print("=" * 60)
    
    return success_count > 0


def test_llm_client():
    """测试LLM客户端"""
    print("\n" + "=" * 60)
    print("🧪 测试3: LLM客户端连接")
    print("=" * 60)
    
    try:
        from backend.pipeline.llm_client import LLMClient
        
        print("⏳ 初始化LLM客户端...")
        client = LLMClient()
        print("✅ 客户端初始化成功")
        
        print("⏳ 测试简单对话...")
        response = client.chat("请用中文说'你好'")
        print(f"✅ LLM响应: {response}")
        
        return True
    except Exception as e:
        print(f"❌ LLM测试失败: {e}")
        logger.error(f"LLM client error: {e}", exc_info=True)
        return False


def main():
    """主测试流程"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "dismantle_excel.py 测试套件" + " " * 20 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # 1. 检查环境
    if not check_environment():
        print("\n❌ 环境检查失败，无法继续测试")
        sys.exit(1)
    
    # 2. 测试LLM客户端
    llm_ok = test_llm_client()
    
    # 3. 测试单文件处理
    if llm_ok:
        single_ok = test_single_file()
    else:
        print("\n⚠️  跳过文件处理测试（LLM客户端不可用）")
        single_ok = False
    
    # 4. 可选：测试批量处理
    if single_ok:
        print("\n是否进行批量处理测试？这可能需要较长时间和较多API调用。")
        user_input = input("输入 'y' 继续，其他键跳过: ").strip().lower()
        if user_input == 'y':
            test_batch_processing()
        else:
            print("⏭️  跳过批量处理测试")
    
    # 总结
    print("\n" + "=" * 60)
    print("🎉 测试完成！")
    print("=" * 60)
    print("📝 查看详细日志: test_dismantle.log")
    print("📂 查看输出文件: backend/files/processed/")
    print("=" * 60)


if __name__ == '__main__':
    main()

