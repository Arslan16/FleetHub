import axios from "axios";


export async function sendGenTokenRequest(serverId: number | undefined) {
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