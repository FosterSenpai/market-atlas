from fastapi import FastAPI

from market_atlas.config import Settings

settings = Settings()
app = FastAPI(title=settings.app_name, version=settings.app_version)


# Endpoint to check status
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}
