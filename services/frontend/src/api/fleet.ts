import axios from "axios";
import type { Server } from "../types/server";


export async function getFullServerInfo(serverId: number | undefined) {
    const response = await axios.post(
        `${import.meta.env.VITE_FLEET_SERVICE_URL}/get-full-info`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    );
    return response.data.server;
}

export async function getCreateServerFileds() {
    const response = await axios.get(
        `${import.meta.env.VITE_FLEET_SERVICE_URL}/create`,
        {
            withCredentials: true
        }
    );
    return response.data.fields;
}

export async function getOverviewServerFileds() {
    const response = await axios.get(
        `${import.meta.env.VITE_FLEET_SERVICE_URL}/get-full-info`,
        {
            withCredentials: true
        }
    );
    return response.data.fields;
}

export async function updateServerInfo(server: Server): Promise<{ ok: boolean; error?: string }> {
    const response = await axios.post(
        `${import.meta.env.VITE_FLEET_SERVICE_URL}/update`,
        {
            id: server.static.id,
            ...server.editable
        },
        {
            withCredentials: true
        }
    )
    return response.data;
}


export async function deleteServerInfo(serverId: number): Promise<{ok: boolean}> {
    const response = await axios.post(
        `${import.meta.env.VITE_FLEET_SERVICE_URL}/delete`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    )
    return response.data
}
