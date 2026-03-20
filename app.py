from flask import Flask, request, jsonify
import subprocess, tempfile, os

app = Flask(__name__)

# 🔒 chặn code nguy hiểm (basic)
def is_safe(code):
    banned = ["import os", "import sys", "subprocess", "open("]
    return not any(b in code for b in banned)


# ================= RUN SINGLE =================
@app.route("/run", methods=["POST"])
def run():

    data = request.json
    code = data.get("code")
    input_data = data.get("input", "")
    language = data.get("language")

    if not code:
        return jsonify({"error": "No code"})

    if not is_safe(code):
        return jsonify({"error": "Unsafe code detected"})

    try:

        # ===== PYTHON =====
        if language == "python":

            with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as f:
                f.write(code.encode())
                filename = f.name

            result = subprocess.run(
                ["python3", filename],
                input=input_data.encode(),
                capture_output=True,
                timeout=2
            )

            os.remove(filename)

        # ===== C++ =====
        elif language == "cpp":

            with tempfile.NamedTemporaryFile(delete=False, suffix=".cpp") as f:
                f.write(code.encode())
                cpp_file = f.name

            exe_file = cpp_file + ".out"

            compile = subprocess.run(
                ["g++", cpp_file, "-O2", "-o", exe_file],
                capture_output=True
            )

            if compile.returncode != 0:
                return jsonify({
                    "error": compile.stderr.decode()
                })

            result = subprocess.run(
                [exe_file],
                input=input_data.encode(),
                capture_output=True,
                timeout=2
            )

            os.remove(cpp_file)
            os.remove(exe_file)

        else:
            return jsonify({"error": "Unsupported language"})

        return jsonify({
            "stdout": result.stdout.decode(),
            "stderr": result.stderr.decode()
        })

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Time limit exceeded"})

    except Exception as e:
        return jsonify({"error": str(e)})


# ================= RUN BATCH =================
@app.route("/run-batch", methods=["POST"])
def run_batch():

    data = request.json
    code = data.get("code")
    tests = data.get("tests", [])
    language = data.get("language")

    results = []

    if not code:
        return jsonify({"error": "No code"})

    if not is_safe(code):
        return jsonify({"error": "Unsafe code detected"})

    try:

        # ===== PYTHON =====
        if language == "python":

            with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as f:
                f.write(code.encode())
                filename = f.name

            for t in tests:

                input_data = t.get("input", "")
                expected = (t.get("output") or "").strip()

                try:
                    result = subprocess.run(
                        ["python3", filename],
                        input=input_data.encode(),
                        capture_output=True,
                        timeout=2
                    )

                    output = result.stdout.decode().strip()

                    ok = output.strip() == expected.strip()

                    results.append({
                        "input": input_data,
                        "expected": expected,
                        "output": output,
                        "ok": ok
                    })

                except Exception as e:
                    results.append({
                        "input": input_data,
                        "error": str(e),
                        "ok": False
                    })

            os.remove(filename)

        # ===== C++ =====
        elif language == "cpp":

            with tempfile.NamedTemporaryFile(delete=False, suffix=".cpp") as f:
                f.write(code.encode())
                cpp_file = f.name

            exe_file = cpp_file + ".out"

            compile = subprocess.run(
                ["g++", cpp_file, "-O2", "-o", exe_file],
                capture_output=True
            )

            if compile.returncode != 0:
                return jsonify({
                    "error": compile.stderr.decode()
                })

            for t in tests:

                input_data = t.get("input", "")
                expected = (t.get("output") or "").strip()

                try:
                    result = subprocess.run(
                        [exe_file],
                        input=input_data.encode(),
                        capture_output=True,
                        timeout=2
                    )

                    output = result.stdout.decode().strip()

                    ok = output.strip() == expected.strip()

                    results.append({
                        "input": input_data,
                        "expected": expected,
                        "output": output,
                        "ok": ok
                    })

                except Exception as e:
                    results.append({
                        "input": input_data,
                        "error": str(e),
                        "ok": False
                    })

            os.remove(cpp_file)
            os.remove(exe_file)

        else:
            return jsonify({"error": "Unsupported language"})

        return jsonify({
            "results": results
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        })


# ================= HEALTH CHECK =================
@app.route("/")
def home():
    return "Judge Server Running 🚀"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)