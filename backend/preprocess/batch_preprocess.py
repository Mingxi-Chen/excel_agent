"""
批量预处理Excel文件的一键入口
清洗 → 元数据 → 向量索引
"""
import os
import sys
import logging
import glob
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.preprocess.dismantle_excel import main_unmerge_file
from backend.preprocess.build_excel_metadata import batch_build_metadata
from backend.preprocess.build_vector_store import build_vector_store

logger = logging.getLogger(f'excel_agent_preprocessing.{__name__}')


def setup_directories():
    """创建必要的目录结构"""
    directories = [
        './backend/files/original',
        './backend/files/processed',
        './backend/files/vector_store'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Directory ensured: {directory}")


def step1_clean_excel_files(original_folder: str, processed_folder: str) -> int:
    """
    步骤1: 清洗Excel文件
    
    Returns:
        int: 成功处理的文件数
    """
    print("\n" + "="*60)
    print("步骤 1/3: 清洗Excel文件")
    print("="*60)
    
    excel_files = glob.glob(os.path.join(original_folder, '*.xlsx'))
    if not excel_files:
        logger.warning(f"No Excel files found in {original_folder}")
        print(f"❌ 在 {original_folder} 中没有找到Excel文件")
        return 0
    
    print(f"找到 {len(excel_files)} 个Excel文件")
    
    success_count = 0
    for i, input_file in enumerate(excel_files, 1):
        file_name = os.path.basename(input_file)
        output_file = os.path.join(
            processed_folder, 
            file_name.replace('.xlsx', '_processed.xlsx')
        )
        
        print(f"\n[{i}/{len(excel_files)}] 处理: {file_name}")
        
        try:
            result = main_unmerge_file(input_file, output_file)
            if result:
                print(f"  ✅ 成功: {file_name}")
                success_count += 1
            else:
                print(f"  ❌ 失败: {file_name}")
        except Exception as e:
            logger.error(f"Error processing {file_name}: {e}", exc_info=True)
            print(f"  ❌ 失败: {file_name} - {str(e)}")
    
    print(f"\n清洗完成: {success_count}/{len(excel_files)} 个文件成功")
    return success_count


def step2_build_metadata(processed_folder: str) -> int:
    """
    步骤2: 构建元数据
    
    Returns:
        int: 成功处理的文件数
    """
    print("\n" + "="*60)
    print("步骤 2/3: 构建元数据")
    print("="*60)
    
    metadata_list = batch_build_metadata(processed_folder, processed_folder)
    
    print(f"\n元数据构建完成: {len(metadata_list)} 个文件")
    return len(metadata_list)


def step3_build_vector_store(metadata_folder: str, vector_store_folder: str) -> bool:
    """
    步骤3: 构建向量索引
    
    Returns:
        bool: 是否成功
    """
    print("\n" + "="*60)
    print("步骤 3/3: 构建FAISS向量索引")
    print("="*60)
    
    try:
        vector_store = build_vector_store(metadata_folder, vector_store_folder)
        if vector_store:
            print(f"\n向量索引构建完成: {vector_store.index.ntotal} 个文档")
            return True
        else:
            print("\n❌ 向量索引构建失败")
            return False
    except Exception as e:
        logger.error(f"Error building vector store: {e}", exc_info=True)
        print(f"\n❌ 向量索引构建失败: {str(e)}")
        return False


def main():
    """主函数：执行完整的预处理流程"""
    print("\n" + "🚀" + " "*22 + "Excel智能体预处理流水线" + " "*22 + "🚀")
    
    # 配置路径
    original_folder = './backend/files/original'
    processed_folder = './backend/files/processed'
    vector_store_folder = './backend/files/vector_store'
    
    # 确保目录存在
    setup_directories()
    
    # 步骤1: 清洗Excel
    cleaned_count = step1_clean_excel_files(original_folder, processed_folder)
    if cleaned_count == 0:
        print("\n❌ 没有成功清洗任何文件，流程终止")
        return
    
    # 步骤2: 构建元数据
    metadata_count = step2_build_metadata(processed_folder)
    if metadata_count == 0:
        print("\n❌ 没有成功构建任何元数据，流程终止")
        return
    
    # 步骤3: 构建向量索引
    vector_success = step3_build_vector_store(processed_folder, vector_store_folder)
    
    # 总结
    print("\n" + "="*60)
    print("预处理完成！")
    print("="*60)
    print(f"✅ 清洗文件: {cleaned_count} 个")
    print(f"✅ 元数据: {metadata_count} 个")
    print(f"{'✅' if vector_success else '❌'} 向量索引: {'成功' if vector_success else '失败'}")
    print("\n文件位置:")
    print(f"  - 原始文件: {original_folder}")
    print(f"  - 处理后文件: {processed_folder}")
    print(f"  - 向量索引: {vector_store_folder}")
    print("="*60)


if __name__ == '__main__':
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('preprocessing.log'),
            logging.StreamHandler()
        ]
    )
    
    main()