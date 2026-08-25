import axios from "axios";
import type { FilesResponse } from "../types/files";


interface GetFilesParams {
    sessionId: string;
    path?: string;
}

export async function getFiles({
    sessionId,
    path = "/",
}: GetFilesParams): Promise<FilesResponse> {
    const response = await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/`, // слеш в конце адреса важен!
        {
            session_id: sessionId,
            path: path
        }
    );

    return response.data;
}

interface DownloadFileParams {
    sessionId: string;
    path: string;
}

export async function downloadFile({
    sessionId,
    path,
}: DownloadFileParams): Promise<Blob> {
    const response = await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/download`,
        {
            session_id: sessionId,
            path,
        },
        {
            responseType: "blob",
        },
    );

    return response.data;
}


interface DeleteFileParams {
    sessionId: string;
    path: string;
}


export async function deleteFile({
    sessionId,
    path
}: DeleteFileParams): Promise<Blob> {
    const response = await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/delete`,
        {
            session_id: sessionId,
            path,
        },
        {
            responseType: "blob",
        },
    );

    return response.data;
}

interface UploadFileParams {
    sessionId: string;
    path: string;
    file: File;
}

export async function uploadFile({
    sessionId,
    path,
    file,
}: UploadFileParams): Promise<void> {
    const formData = new FormData();

    formData.append("session_id", sessionId);
    formData.append("path", path);
    formData.append("file", file);

    await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/upload`,
        formData,
    );
}

interface CreateDirectoryParams {
    sessionId: string;
    path: string;
    name: string;
}

export async function createDirectory({
    sessionId,
    path,
    name,
}: CreateDirectoryParams): Promise<void> {
    await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/create`,
        {
            type: "Directory",
            session_id: sessionId,
            path,
            name,
        },
    );
}

export async function createFile({
    sessionId,
    path,
    name,
}: CreateDirectoryParams): Promise<void> {
    await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/create`,
        {
            type: "File",
            session_id: sessionId,
            path,
            name,
        },
    );
}

interface RenameFileParams {
    sessionId: string;
    path: string;
    name: string;
}

export async function renameFile({
    sessionId,
    path,
    name,
}: RenameFileParams): Promise<void> {
    await axios.post(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files/rename`,
        {
            session_id: sessionId,
            path,
            name,
        },
    );
}
