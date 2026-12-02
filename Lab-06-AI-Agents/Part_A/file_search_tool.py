
from pathlib import Path
from langchain_core.tools import tool


@tool
def file_search_tool(directory: str, extension: str) -> str:
    """Find files by extension inside a specified directory.

    Args:
        directory: Folder path to search.
        extension: File extension such as .pdf, .txt, or .py.
    """

    folder = Path(directory).expanduser()

    if not folder.exists() or not folder.is_dir():
        return f"Error: Directory not found: {directory}"

    extension = extension.strip().lower()

    if not extension.startswith("."):
        extension = "." + extension

    try:
        matching_files = sorted(
            (
                path for path in folder.rglob("*")
                if path.is_file()
                and path.suffix.lower() == extension
            ),
            key=lambda path: str(path).lower()
        )

        if not matching_files:
            return f"No {extension} files found in {folder}"

        results = [
            str(path) for path in matching_files[:50]
        ]

        output = "\n".join(results)

        if len(matching_files) > 50:
            output += (
                f"\n...and {len(matching_files) - 50} "
                "more files."
            )

        return (
            f"Found {len(matching_files)} "
            f"{extension} file(s):\n{output}"
        )

    except (OSError, PermissionError) as error:
        return f"File search error: {error}"


if __name__ == "__main__":
    result = file_search_tool.invoke({
        "directory": r"D:\LLMS\Lab sheets",
        "extension": ".pdf"
    })

    print(result)
