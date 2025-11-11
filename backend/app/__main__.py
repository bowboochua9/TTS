"""Entry point for running the backend as a module: python -m backend.app"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("backend.app:create_app", host="127.0.0.1", port=8000, reload=True, factory=True)
