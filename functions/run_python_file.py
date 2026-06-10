import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the specified directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))

        if os.path.commonpath([abs_working_dir, target_file]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args:
            command.extend(args)
        result = subprocess.run(command, stdout=None, stderr=None, capture_output=True, text=True, timeout=30)
        
        output_str = ""
        if result.returncode != 0:
            output_str = f"Process exited with code {result.returncode}"
        if not result.stdout and not result.stderr:
            output_str += "No output produced"
        else:
            output_str += f"STDOUT:{result.stdout}\nSTDERR:{result.stderr}"
        return output_str
    except Exception as e:
        return f"Error executing Python file: {e}"