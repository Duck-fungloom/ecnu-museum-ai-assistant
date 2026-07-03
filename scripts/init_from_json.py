# 从JSON文件初始化向量库
# 不依赖MySQL，直接从项目raw_data导入

import sys
import os
import json
import glob

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.vector_service import vector_service
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def load_json_files():
    """加载所有文物JSON数据文件"""
    raw_data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app', 'raw_data')
    all_artifacts = []

    json_files = glob.glob(os.path.join(raw_data_dir, '*.json'))
    logger.info(f"发现 {len(json_files)} 个数据文件: {[os.path.basename(f) for f in json_files]}")

    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 数据格式适配：将不同JSON结构统一为artifact格式
            if isinstance(data, list):
                for item in data:
                    artifact = normalize_artifact(item)
                    if artifact:
                        all_artifacts.append(artifact)
            elif isinstance(data, dict):
                # 处理问答对格式
                if 'questions' in data:
                    for q in data['questions']:
                        all_artifacts.append({
                            'id': hash(q['question']) % 100000,
                            'name': q['question'],
                            'category': '常见问题',
                            'collection': '咨询服务',
                            'era': '现代',
                            'description': q['answer'],
                            'image_url': '',
                            'three_d_url': ''
                        })

        except Exception as e:
            logger.error(f"读取文件失败 {json_file}: {e}")

    logger.info(f"共加载 {len(all_artifacts)} 条文物记录")
    return all_artifacts


def normalize_artifact(item):
    """将不同格式的JSON数据统一为标准artifact格式"""
    if not isinstance(item, dict):
        return None

    # 格式A: 历史文物馆格式（中文键）
    if '中文名' in item:
        return {
            'id': int(str(item.get('藏品序列号', '0'))[:6] or '0'),
            'name': item.get('中文名', ''),
            'category': item.get('材质', '未知') + '器',
            'collection': item.get('保藏地点', '未知'),
            'era': item.get('时代', '未知'),
            'description': item.get('简述', ''),
            'image_url': item.get('image_urls', [''])[0] if item.get('image_urls') else '',
            'three_d_url': ''
        }

    # 格式B: 古钱币格式
    if 'name' in item:
        return {
            'id': item.get('id', hash(item.get('name', '')) % 100000),
            'name': item.get('name', ''),
            'category': item.get('category', '未知'),
            'collection': item.get('collection', '未知'),
            'era': item.get('era', '未知'),
            'description': item.get('description', ''),
            'image_url': item.get('image_url', ''),
            'three_d_url': item.get('three_d_url', '')
        }

    # 格式C: 民俗/展览格式
    if 'title' in item or 'exhibition_name' in item:
        title = item.get('title') or item.get('exhibition_name', '')
        return {
            'id': item.get('id', hash(title) % 100000),
            'name': title,
            'category': item.get('category', '展览'),
            'collection': item.get('location', '未知'),
            'era': item.get('date', '现代'),
            'description': item.get('description', item.get('intro', '')),
            'image_url': item.get('image_url', ''),
            'three_d_url': ''
        }

    return None


def init_from_json():
    """从JSON文件初始化向量库"""
    logger.info("开始从JSON文件初始化向量库...")

    artifacts = load_json_files()

    if not artifacts:
        logger.warning("没有加载到任何文物数据")
        return False

    success_count = 0
    for artifact in artifacts:
        try:
            if vector_service.add_artifact_to_knowledge_base(artifact):
                success_count += 1
        except Exception as e:
            logger.error(f"添加文物失败 {artifact.get('name', '?')}: {e}")

    logger.info(f"向量库初始化完成！成功导入 {success_count}/{len(artifacts)} 条记录")
    return True


if __name__ == "__main__":
    init_from_json()
