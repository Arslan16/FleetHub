import axios from "axios";
import { type AgentInfo } from "../types/agentInfo";


export async function sendGenTokenRequest(serverId: number) {
    const response = await axios.post(
        `${import.meta.env.VITE_AGENT_GATEWAY_SERVICE_URL}/gen-token`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    );
    return response.data.token;
}


export async function sendGetAgentInfo(serverId: number): Promise<AgentInfo> {
    const response = await axios.post(
        `${import.meta.env.VITE_AGENT_GATEWAY_SERVICE_URL}/get-agent-info`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    );
    return response.data;
}


export async function sendRevokeTokenRequest(serverId: number) {
    const response = await axios.post(
        `${import.meta.env.VITE_AGENT_GATEWAY_SERVICE_URL}/revoke-token`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    )
    return response.data
}


export async function downloadAgent() {
    const response = await axios.get(
        `${import.meta.env.VITE_AGENT_GATEWAY_SERVICE_URL}/download`,
        {
            withCredentials: true,
            responseType: "blob"
        }
    );

    return response.data;
}
