
import argparse, os
from transpiler import convert_code
from parity import run_python_code_and_capture, compare_output

def read(p):
    with open(p, "r", encoding="utf-8") as f:
        return f.read()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", required=True, help="Path to COBOL sample")
    ap.add_argument("--target", default="python", choices=["python", "java"], help="Target language")
    ap.add_argument("--model", default="codellama:7b-instruct")
    ap.add_argument("--force-rule-based", action="store_true")
    ap.add_argument("--golden", default=None, help="Golden output path (txt)")
    args = ap.parse_args()

    legacy = read(args.sample)
    code, engine, notes = convert_code(legacy, args.target, model=args.model, force_rule_based=args.force_rule_based)
    print(f"[engine] {engine} :: {notes}")
    print("\n[generated]\n" + "-"*60)
    print(code)
    print("-"*60)

    if args.target.lower() != "python":
        print("Parity run is Python-only in this POC. Skipping execution.")
        return

    rc, out, err = run_python_code_and_capture(code)
    if rc != 0:
        print("[error] Generated code exited with non-zero status.")
        print(err)
        return

    if args.golden is None:
        print("\n[program output]\n" + "-"*60)
        print(out)
        print("-"*60)
        return

    expected = read(args.golden)
    ok, diff = compare_output(out, expected)
    if ok:
        print("[parity] ✅ Output matches golden.")
    else:
        print("[parity] ❌ Mismatch.\n" + diff)

if __name__ == "__main__":
    main()
