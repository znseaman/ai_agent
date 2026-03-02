import os

from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        working_directory_abs_path = os.path.abspath(working_directory)
        file_abs_path = os.path.normpath(os.path.join(working_directory_abs_path, file_path))
        inside_working_directory = os.path.commonpath([working_directory_abs_path, file_abs_path]) == working_directory_abs_path

        if not inside_working_directory:
            raise Exception(f'Cannot write to "{file_path}" as it is outside the permitted working directory')
        
        if os.path.isdir(file_abs_path):
            raise Exception(f'Cannot write to "{file_abs_path}" as it is a directory')
        
        os.makedirs(os.path.dirname(file_abs_path), exist_ok=True)
        
        with open(file_abs_path, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write content to a file in a specified directory relative to the working directory with specified contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the file to be written, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file",
            ),
        },
        required=["file_path", "content"],
    ),
)


