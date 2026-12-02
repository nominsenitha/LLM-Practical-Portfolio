
from pathlib import Path
from langchain_core.tools import tool


# Restrict file creation to this project's workspace
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "created_files"


@tool
def file_creation_tool(filename: str, content: str) -> str:
    """Create a new UTF-8 text file in the Lab 06 created_files folder.

    Args:
        filename: Name of the new text file, such as test.txt.
        content: Text to write inside the new file.
    """

    filename = filename.strip()

    # Allow simple .txt filenames only
    if (
        not filename
        or filename in {".", ".."}
        or "/" in filename
        or "\\" in filename
        or ":" in filename
        or not filename.lower().endswith(".txt")
    ):
        return "Error: Provide a simple .txt filename, such as test.txt."

    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        file_path = OUTPUT_DIR / filename

        # "x" prevents overwriting an existing file
        with file_path.open("x", encoding="utf-8") as file:
            file.write(content)

        return f"File created successfully: {file_path}"

    except FileExistsError:
        return f"Error: File already exists: {filename}"

    except OSError as error:
        return f"File creation error: {error}"


if __name__ == "__main__":
    result = file_creation_tool.invoke({
        "filename": "test.txt",
        "content": "Hello World"
    })

    print(result)
