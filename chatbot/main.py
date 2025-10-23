from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.session_routes import router
from routes.checkpointer_routes import router as checkpointer_router

app = FastAPI(
    title="Multi-Agent Chatbot", 
    version="1.0.0"
)

# Add security scheme for Swagger UI
app.openapi_schema = None

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    from fastapi.openapi.utils import get_openapi
    openapi_schema = get_openapi(
        title="Multi-Agent Chatbot",
        version="1.0.0",
        description="JWT-protected Multi-Agent Chatbot API",
        routes=app.routes,
    )
    
    # Add JWT Bearer security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    
    # Apply security to all endpoints except root/health
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            if path not in ["/", "/health", "/test-auth"]:
                openapi_schema["paths"][path][method]["security"] = [
                    {"BearerAuth": []}
                ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)
app.include_router(checkpointer_router, prefix="/checkpointer", tags=["Checkpointer"])

@app.get("/")
async def root():
    return {"message": "Multi-Agent Chatbot API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/test-auth")
async def test_auth():
    return {"message": "Use the Authorize button in Swagger UI to add Bearer token"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)