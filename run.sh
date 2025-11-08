uv venv --python 3.10
source .venv/bin/activate
python -m ensurepip
cd TTS
python -m pip install  --use-deprecated=legacy-resolver -e . -q
cd ..
python -m pip install -r requirements.txt

python -m uvicorn app.main:app --reload --port 8000