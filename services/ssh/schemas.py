from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class FileEntry(BaseModel):
    name: str
    path: str
    size: int
    modifiedAt: datetime
    isDirectory: bool


class FilesResponse(BaseModel):
    path: str
    entries: list[FileEntry]


class GetFiles(BaseModel):
    session_id: str
    path: str


class DownloadFileRequest(BaseModel):
    session_id: str
    path: str


class DeleteFileRequest(BaseModel):
    session_id: str
    path: str


class CreateFileRequest(BaseModel):
    session_id: str
    path: str
    name: str
    type: Literal["Directory", "File"]


class RenameFileRequest(BaseModel):
    session_id: str
    path: str
    name: str
