import subprocess
import sys
import tempfile
import os
from Constants import RUN_TIMEOUT


def run_code(code_string, timeout=RUN_TIMEOUT):
    #Note: this section was writen with AI as I am not comfident with this section of python, I am still trying to learn and futrue changes will be done by me
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as temp_file:
        temp_file.write(code_string)
        temp_path = temp_file.name

    try:
        result = subprocess.run(
            [sys.executable, temp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        output = result.stdout
        if result.stderr:
            if output and not output.endswith("\n"):
                output += "\n"
            output += result.stderr

        if not output:
            output = f"(process exited with code {result.returncode}, no output)"

        return output

    except subprocess.TimeoutExpired:
        return f"Error: code timed out after {timeout} seconds."

    except Exception as e:
        return f"Error running code: {e}"

    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass
