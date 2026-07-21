import subprocess
import sys
import tempfile

def run_code(code_string):
    if not code_string.strip():
        print("No code to run!")
        return

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as temp_file:
        temp_file.write(code_string)
        temp_path = temp_file.name

    subprocess.Popen([sys.executable, temp_path])