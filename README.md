
# Code Re-Engineering Agent (POC)

Local, no-API prototype to convert legacy code (e.g., COBOL) to modern Python/Java using **Ollama** (optional) with a **rule-based fallback** and a **parity checker**.

## Features
- Streamlit UI for code conversion
- **Ollama** integration for local LLMs (e.g., `codellama:7b-instruct`) — optional
- **Rule-based fallback** so the demo works even without models
- Python parity harness to run generated Python and compare to golden outputs
- Sample COBOL program and expected output
- Minimal tests for the rule-based converter

## Requirements
- Python 3.9+
- (Optional) Ollama installed and a local model pulled (e.g., `codellama:7b-instruct`)

## Install
```bash
pip install -r requirements.txt
```

If you plan to use Ollama (optional):
```bash
# Install ollama from https://ollama.ai/download
ollama pull codellama:7b-instruct
```

## Run the UI
```bash
streamlit run app.py
```

## CLI parity check (Python target only)
```bash
python run_parity.py --sample samples/hello.cobol --target python --golden golden/hello.txt
```

## What works in rule-based mode
- `DISPLAY 'text'` → Python `print('text')` or Java `System.out.println("text");`
- Simple `COMPUTE var = a + b` with numeric literals → translated to Python/Java
- `STOP RUN.` → returns/exit
(It's deliberately small for demo; extend easily in `rule_based.py`.)

## Project Structure
```
code-reengineering-agent/
├─ app.py                # Streamlit UI
├─ transpiler.py         # LLM/Ollama call + normalization
├─ rule_based.py         # Deterministic fallback converter
├─ parity.py             # Python-only parity harness
├─ run_parity.py         # CLI for parity check
├─ requirements.txt
├─ samples/
│  └─ hello.cobol
├─ golden/
│  └─ hello.txt
├─ outputs/
│  └─ (generated files)
└─ tests/
   └─ test_rule_based.py
```
