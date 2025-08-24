
import re
from typing import Tuple

def _strip_period(line: str) -> str:
    return line[:-1] if line.strip().endswith('.') else line

def cobol_to_python(cobol_code: str) -> str:
    """
    Very small, deterministic COBOL -> Python converter for POC.
    Supports:
      - DISPLAY 'TEXT'
      - COMPUTE VAR = <int> + <int>
      - STOP RUN.
    """
    lines = cobol_code.splitlines()
    py = ["def main():"]
    indent = "    "
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        line = _strip_period(line)

        # DISPLAY 'TEXT'
        m = re.match(r"DISPLAY\s+['\"](.+?)['\"]", line, flags=re.IGNORECASE)
        if m:
            py.append(f"{indent}print({m.group(1)!r})")
            continue

        # COMPUTE VAR = A + B (only numeric literals for POC)
        m = re.match(r"COMPUTE\s+([A-Za-z][A-Za-z0-9_-]*)\s*=\s*([0-9]+)\s*\+\s*([0-9]+)", line, flags=re.IGNORECASE)
        if m:
            var, a, b = m.groups()
            py.append(f"{indent}{var.lower()} = {int(a)} + {int(b)}")
            continue

        # STOP RUN
        if re.match(r"STOP\s+RUN", line, flags=re.IGNORECASE):
            py.append(f"{indent}return")
            continue

        # Ignore division headers
        if any(line.upper().startswith(x) for x in ["IDENTIFICATION DIVISION", "PROGRAM-ID", "ENVIRONMENT DIVISION", "DATA DIVISION", "PROCEDURE DIVISION"]):
            continue

        # Fallback: comment unknown lines
        py.append(f"{indent}# TODO: Unhandled COBOL: {line}")

    py.append("")
    py.append('if __name__ == "__main__":')
    py.append("    main()")
    return "\n".join(py)

def cobol_to_java(cobol_code: str) -> str:
    """
    Very small COBOL -> Java (POC). Same support as Python path.
    """
    lines = cobol_code.splitlines()
    body = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        line = _strip_period(line)

        m = re.match(r"DISPLAY\s+['\"](.+?)['\"]", line, flags=re.IGNORECASE)
        if m:
            body.append(f'        System.out.println("{m.group(1)}");')
            continue

        m = re.match(r"COMPUTE\s+([A-Za-z][A-Za-z0-9_-]*)\s*=\s*([0-9]+)\s*\+\s*([0-9]+)", line, flags=re.IGNORECASE)
        if m:
            var, a, b = m.groups()
            body.append(f"        int {var.lower()} = {int(a)} + {int(b)};")
            continue

        if re.match(r"STOP\s+RUN", line, flags=re.IGNORECASE):
            body.append("        return;")
            continue

        if any(line.upper().startswith(x) for x in ["IDENTIFICATION DIVISION", "PROGRAM-ID", "ENVIRONMENT DIVISION", "DATA DIVISION", "PROCEDURE DIVISION"]):
            continue

        body.append(f'        // TODO: Unhandled COBOL: {line}')

    java = [
        "public class Main {",
        "    public static void main(String[] args) {",
        *body,
        "    }",
        "}",
        ""
    ]
    return "\n".join(java)

def convert_cobol(cobol_code: str, target: str) -> Tuple[str, str]:
    target = target.lower()
    if target == "python":
        return cobol_to_python(cobol_code), "python"
    elif target == "java":
        return cobol_to_java(cobol_code), "java"
    else:
        raise ValueError("Unsupported target language. Use 'Python' or 'Java'.")
