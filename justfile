set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]
export PYTHONIOENCODING := "utf-8"

api-dev:
    uv run --project .\distributor\backend\api fastapi dev .\distributor\backend\api\src\api\__init__.py
