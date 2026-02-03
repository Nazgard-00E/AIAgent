import os
import subprocess

from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", os.path.abspath(target_file)]
        if args is not None:
            command.extend(args)

        outcome = subprocess.run(command, cwd = working_dir_abs, capture_output = True, text = True, timeout = 30)

        output_string = []
        
        if outcome.returncode != 0:
            output_string.append(f"Process exited with code {outcome.returncode}")
        
        if not outcome.stdout and not outcome.stderr:
            output_string.append("No output produced")

        if outcome.stdout:
            output_string.append(f"STDOUT:\n{outcome.stdout}")
        
        if outcome.stderr:
            output_string.append(f"STDERR:\n{outcome.stderr}")

        return "\n".join(output_string)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to run this file, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="In case the user wants to add addional args to run the file they are passed via this argument"
            )
        },
    ),
)