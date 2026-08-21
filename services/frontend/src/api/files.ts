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
        `${import.meta.env.VITE_SSH_SERVICE_URL}/files`,
        {
            session_id: sessionId,
            path: path
        }
    );

    return response.data;
}