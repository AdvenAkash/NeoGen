
import streamlit as st
import os
from transpiler import convert_code
from parity import run_python_code_and_capture, compare_output

st.set_page_config(page_title="Code Re-Engineering Agent (POC)", page_icon="🧠", layout="wide")
st.title("🧠 Code Re-Engineering Agent (POC) — Offline Friendly")

st.caption("Convert legacy COBOL to Python/Java with optional local LLM (Ollama) and a rule-based fallback. Includes a simple parity checker for Python.")

with st.sidebar:
    model = st.selectbox("Ollama Model (optional)", ["codellama:7b-instruct", "starcoder:3b", "phi3"], index=0)
    force_rule = st.checkbox("Force rule-based conversion", value=False)
    st.markdown("---")
    st.write("**Quick Links**")
    st.write("- Sample: `samples/hello.cobol`")
    st.write("- Golden: `golden/hello.txt`")

default_code = """       IDENTIFICATION DIVISION.       PROGRAM-ID. HELLO.       PROCEDURE DIVISION.           DISPLAY 'HELLO WORLD'.           STOP RUN."""

code = st.text_area("Paste legacy COBOL code", height=220, value=default_code)
target = st.selectbox("Target language", ["Python", "Java"], index=0)

col1, col2, col3 = st.columns([1,1,1])

with col1:
    if st.button("🔄 Convert"):
        out, engine, notes = convert_code(code, target, model=model, force_rule_based=force_rule)
        st.session_state["converted"] = out
        st.session_state["engine"] = engine
        st.session_state["notes"] = notes

with col2:
    run_parity = st.button("🧪 Convert + Parity (Python only)")

with col3:
    save_btn = st.button("💾 Save Output")

if "converted" in st.session_state:
    st.subheader("Converted Code")
    st.code(st.session_state["converted"], language=target.lower())
    st.caption(f"Engine: **{st.session_state['engine']}** — {st.session_state['notes']}")

    if run_parity and target.lower() == "python":
        rc, out, err = run_python_code_and_capture(st.session_state["converted"])
        st.subheader("Program Output")
        st.code(out or "(no output)")
        golden_path = "golden/hello.txt"
        if os.path.exists(golden_path):
            with open(golden_path, "r", encoding="utf-8") as f:
                expected = f.read()
            ok, diff = compare_output(out, expected)
            if ok:
                st.success("✅ Output matches golden")
            else:
                st.error("❌ Output differs from golden")
                st.code(diff)
        else:
            st.info("No golden found. Add one in `golden/` to enable parity matching.")

    if save_btn:
        os.makedirs("outputs", exist_ok=True)
        fname = f"outputs/converted_{target.lower()}.txt"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(st.session_state["converted"])
        st.success(f"Saved to {fname}")
else:
    st.info("Paste COBOL and click **Convert**.")

st.markdown("---")
st.markdown("**Tip:** If you don't have Ollama or a model, enable *Force rule-based conversion* in the sidebar.")
