
import subprocess
import shutil
import re
from typing import Tuple
from rule_based import convert_cobol

def _strip_code_fences(text: str) -> str:
    # Remove ```lang ... ``` fences if model returns them
    t = text.strip()
    t = re.sub(r"^```[a-zA-Z0-9_+-]*\n", "", t)
    t = re.sub(r"\n```$", "", t)
    return t.strip()

def _has_ollama() -> bool:
    return shutil.which("ollama") is not None

def _run_ollama(prompt: str, model: str) -> str:
    result = subprocess.run(
    ["ollama", "run", model, prompt],
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="ignore"
)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or "Ollama run failed.")
    return result.stdout

def convert_code_ollama(legacy_code: str, target: str, model: str = "codellama:7b-instruct") -> str:
    prompt = f"""You are a precise code migration assistant.
Convert the following COBOL code to idiomatic {target}.
Preserve behavior. Output ONLY the {target} code without explanations.

COBOL:
{legacy_code}
"""
    raw = _run_ollama(prompt, model)
    return _strip_code_fences(raw)

def convert_code(legacy_code: str, target: str, model: str = "codellama:7b-instruct", force_rule_based: bool = False) -> Tuple[str, str, str]:
    """
    Returns (generated_code, engine, notes)
    engine: 'ollama' or 'rule-based'
    notes: message about which path was used
    """
    if force_rule_based:
        code, lang = convert_cobol(legacy_code, target)
        return code, "rule-based", "Forced rule-based conversion."
    if _has_ollama():
        try:
            code = convert_code_ollama(legacy_code, target, model=model)
            return code, "ollama", f"Ollama model: {model}"
        except Exception as e:
            code, lang = convert_cobol(legacy_code, target)
            return code, "rule-based", f"Ollama failed: {e}. Fell back to rule-based."
    else:
        code, lang = convert_cobol(legacy_code, target)
        return code, "rule-based", "Ollama not found. Using rule-based conversion."
