import os
from io import BytesIO

from markitdown import MarkItDown, StreamInfo
from pydantic import Field


def binary_document_to_markdown(binary_data: bytes, file_type: str) -> str:
    """Converts binary document data to markdown-formatted text."""
    md = MarkItDown()
    file_obj = BytesIO(binary_data)
    stream_info = StreamInfo(extension=file_type)
    result = md.convert(file_obj, stream_info=stream_info)
    return result.text_content


def document_path_to_markdown(
    file_path: str = Field(
        description="Path to a document file on disk, such as a .docx or .pdf file"
    ),
) -> str:
    """Convert a document file on disk to markdown text.

    Reads the file at the given path, determines its type from the file
    extension, and returns its contents as markdown. Supports the formats
    handled by markitdown, including DOCX and PDF.

    When to use:
    - When the user gives you a path to a document and wants its text
    - When you need a document's content in a markdown form you can read or quote

    When not to use:
    - When you already have the document's bytes in memory (use
      binary_document_to_markdown instead)
    - When the file has no extension, since the type cannot be determined

    Raises:
    - FileNotFoundError if the path does not point to an existing file
    - ValueError if the file has no extension

    Examples:
    >>> document_path_to_markdown("reports/q3.docx")
    '# Q3 Report\\n\\nRevenue grew...'
    >>> document_path_to_markdown("missing.pdf")
    FileNotFoundError: No such file: missing.pdf
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"No such file: {file_path}")

    extension = os.path.splitext(file_path)[1].lstrip(".").lower()
    if not extension:
        raise ValueError(f"Cannot determine file type, no extension: {file_path}")

    with open(file_path, "rb") as f:
        binary_data = f.read()

    return binary_document_to_markdown(binary_data, extension)
