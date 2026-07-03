# 配置管理

class Config:
    # 数据库配置
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "20060529cywl"
    MYSQL_DATABASE = "chatECNU"
    
    # ChromaDB配置
    CHROMA_DB_PATH = "./chromadb"
    
    # DeepSeek API配置
    CHAT_ECNU_BASE_URL = "https://api.deepseek.com"
    CHAT_ECNU_API_KEY = "sk-c4b209843ce44eeebb4d3b4f1ee99e8f"
    
    # 应用配置
    APP_NAME = "华东师大博物馆AI智能导览系统"
    DEBUG = True
    
    # CORS配置
    CORS_ORIGINS = ["*"]
    
    # 模拟模式：当API不可用时使用
    USE_MOCK_MODE = False

# 实例化配置
config = Config()
