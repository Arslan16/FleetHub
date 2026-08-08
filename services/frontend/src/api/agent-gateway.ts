import axios from "axios";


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


export async function sendGetTokenRequest(serverId: number) {
    const response = await axios.post(
        `${import.meta.env.VITE_AGENT_GATEWAY_SERVICE_URL}/get-token`,
        {
            id: serverId
        },
        {
            withCredentials: true
        }
    );
    return response.data.token;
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
