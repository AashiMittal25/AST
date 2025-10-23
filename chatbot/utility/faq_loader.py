import json
import os
from langchain_core.documents import Document
from langchain_mongodb import MongoDBAtlasVectorSearch
from utility.config import client, embeddings, DB_NAME, COLLECTION_NAME, ATLAS_VECTOR_SEARCH_INDEX_NAME
from langchain_core.tools import tool

def load_faqs() -> list[Document]:
    """Load FAQ data and convert to documents for RAG"""
    faq_path = os.path.join(os.path.dirname(__file__), '..', 'faqs.json')
    
    try:
        with open(faq_path, 'r', encoding='utf-8') as f:
            faqs = json.load(f)
        
        documents = []
        for i, faq in enumerate(faqs):
            doc = Document(
                page_content=f"Q: {faq['question']}\nA: {faq['answer']}",
                metadata={
                    "source": "faqs",
                    "question": faq['question'],
                    "type": "faq",
                    "id": i,
                    "user_id": "public"
                }
            )
            documents.append(doc)
        
        return documents
    except Exception as e:
        print(f"Error loading FAQs: {e}")
        return []

def setup_faq_vectorstore():
    """Initialize FAQ vector store in MongoDB Atlas"""
    if not client:
        return None
    
    try:
        collection = client[DB_NAME][COLLECTION_NAME]
        vectorstore = MongoDBAtlasVectorSearch(
            collection=collection,
            embedding=embeddings,
            index_name=ATLAS_VECTOR_SEARCH_INDEX_NAME,
            text_key="text",
            embedding_key="embedding"
        )
        return vectorstore
    except Exception as e:
        print(f"Error setting up FAQ vectorstore: {e}")
        return None

def ingest_faqs():
    """Ingest FAQs into MongoDB Atlas vector store"""
    vectorstore = setup_faq_vectorstore()
    if not vectorstore:
        return False
    
    try:
        collection = client[DB_NAME][COLLECTION_NAME]
        if collection.count_documents({"metadata.type": "faq"}) > 0:
            print("FAQs already ingested")
            return True
        
        faqs = load_faqs()
        if faqs:
            vectorstore.add_documents(faqs)
            print(f"Ingested {len(faqs)} FAQs into vector store")
            return True
    except Exception as e:
        print(f"Error ingesting FAQs: {e}")
    
    return False

@tool
def search_faqs(query: str) -> str:
    """Search FAQs using vector similarity"""
    vectorstore = setup_faq_vectorstore()
    if not vectorstore:
        return "I can help you browse coupons by category or company."
    
    try:
        results = vectorstore.similarity_search(query, k=2)
        if results:
            return results[0].page_content
        else:
            return "I can help you browse coupons, search by category or company. For purchasing and order management, please log in first."
    except Exception as e:
        print(f"Error searching FAQs: {e}")
        return "I can help you browse coupons by category or company."

# Initialize FAQ vectorstore
ingest_faqs()