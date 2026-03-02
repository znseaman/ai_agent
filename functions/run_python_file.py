import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        #print(f"abs_working_dir: {abs_working_dir}")
        
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        #print(f"abs_file_path: {abs_file_path}")
        
        inside_common_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
        #print(f"inside_common_path: {inside_common_path}")

        if not inside_common_path:
            return f'Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            return f'"{file_path}" does not exist or is not a regular file'

        file_ext = os.path.splitext(abs_file_path)[1]
        #print(f"file_ext: {file_ext}")

        if file_ext != '.py':
            return f'Error: "{file_path}" is not a Python file'


        command = ["python", abs_file_path]
        if args is not None:
            for arg in args:
                command.extend(arg)

        result = subprocess.run(command, capture_output=True, timeout=30, text=True)

        
        output = []
        if result.returncode != 0:
            output.append(f'Process exited with code {result.returncode}')

        if not result.stdout and not result.stderr:
            output.append(f'No output produced')

        if result.stdout:
            output.append(f'STDOUT: {result.stdout}')

        if result.stderr:
            output.append(f'STDERR: {result.stderr}')

        return ".".join(output)

    except Exception as e:
        return f'Error: executing Python file: {e}'


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run Python file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the Python file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING
                ),
                description="Optional arguments to pass to the Python file to run",
            ),
        },
        required=["file_path"],
    ),
)


