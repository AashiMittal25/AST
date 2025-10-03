import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo import AsyncMongoClient
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
 
 
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))
 
# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")
ATLAS_VECTOR_SEARCH_INDEX_NAME = os.getenv("ATLAS_VECTOR_SEARCH_INDEX_NAME")
 
# Sync MongoDB Client
try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
        socketTimeoutMS=5000,
        tlsAllowInvalidCertificates=True
    )
    # Test connection
    client.admin.command('ping')
    print("MongoDB connection successful")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    print("Starting without MongoDB connection - some features may not work")
    client = None
 
# Async MongoDB Client for checkpointer
try:
    aclient = AsyncMongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
        socketTimeoutMS=5000,
        tlsAllowInvalidCertificates=True
    )
    print("Async MongoDB client initialized")
except Exception as e:
    print(f"Async MongoDB client failed: {e}")
    aclient = None
 
if client:
    db = client[DB_NAME]
    kb_collection = db[COLLECTION_NAME]
    users_collection = db["users"]
    sessions_collection = db["sessions"]
else:
    db = None
    kb_collection = None
    users_collection = None
    sessions_collection = None
 
# Azure OpenAI Configuration
llm = AzureChatOpenAI(
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT")
)
 
embeddings = AzureOpenAIEmbeddings(
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    model="text-embedding-3-small",
    disallowed_special=()
)
 
# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET", "your-default-secret-key")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", 24))

# API Gateway URL (all requests go through gateway)
API_GATEWAY_URL = os.getenv("API_GATEWAY_URL", "http://localhost:8080")

# Service URLs (via API Gateway)
PRODUCT_SERVICE_URL = API_GATEWAY_URL
CART_SERVICE_URL = API_GATEWAY_URL
PAYMENT_SERVICE_URL = API_GATEWAY_URL
USER_SERVICE_URL = API_GATEWAY_URL
 