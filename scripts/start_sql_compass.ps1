Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Set-Location "D:\1_ING_HADIL_25-26\sem2\Compilation\proje4"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}

.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
