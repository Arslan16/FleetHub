import axios from "axios";

import { type Metric } from "../types/metrics";


export async function getMetrics(serverId: number, forLastTime: number): Promise<Metric[]> {
    const response = await axios.post(
        `${import.meta.env.VITE_MONITORING_SERVICE_URL}/get-metrics`,
        {
            id: serverId,
            for_last_seconds: forLastTime
        },
        {
            withCredentials: true
        }
    );
    return response.data;
}
