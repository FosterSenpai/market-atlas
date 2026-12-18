from fastapi import FastAPI

app = FastAPI(title="MarketAtlas API", version="0.1.0")


# Endpoint to check status
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}
