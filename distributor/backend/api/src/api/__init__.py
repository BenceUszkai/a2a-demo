from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def healt():
    return JSONResponse("OK", status_code=200)


def main() -> None:
    print("Hello from api!")
