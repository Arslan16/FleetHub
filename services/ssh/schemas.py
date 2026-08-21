from datetime import datetime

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

