import { useEffect, useState, useRef } from "react";

import { getMetrics } from "../../../../../api/monitoring";
import { useServer } from "../../../../../context/ServerContext";
import LineMetricChart from "./LineChart";

import type { Metric } from "../../../../../types/metrics";
import { useAgent } from "../../../../../context/AgentContex";


function Monitoring() {
const { server } = useServer();
    const { agent } = useAgent();

    const [metrics, setMetrics] = useState<Metric[]>([]);

    const firstRequest = useRef(true);

    useEffect(() => {
        if (server == null || agent?.id == null) {
            setMetrics([]);
            firstRequest.current = true;
            return;
        }

        const fetchMetrics = async () => {
            try {
                if (agent != null && agent.id) {
                    const seconds = firstRequest.current ? 60 : 10;

                    const data = await getMetrics(agent.id, seconds);

                    setMetrics((prev) => {
                        const merged = [...prev, ...data];

                        const unique = Array.from(
                            new Map(
                                merged.map((metric) => [
                                    `${metric.code}-${metric.created_at}`,
                                    metric,
                                ])
                            ).values()
                        );

                        const now = Date.now();
                        const cutoff = now - 60_000;

                        return unique.filter(
                            (metric) =>
                                new Date(metric.created_at).getTime() >= cutoff
                        );
                    });

                    firstRequest.current = false;
                }
            } catch (error) {
                console.error("Failed to fetch metrics:", error);
            }
        };

        fetchMetrics();

        const interval = setInterval(fetchMetrics, 10_000);

        return () => clearInterval(interval);
    }, [server, agent?.id]);

    const cpu = metrics.filter(
        (metric) => metric.code === "cpu_percent",
    );

    const ram = metrics.filter(
        (metric) => metric.code === "ram_percent",
    );

    const disk = metrics.filter(
        (metric) => metric.code === "disk_percent",
    );

    return (
        <div className="grid w-full min-w-0 grid-cols-1 gap-4 pb-10 pt-5">
            <LineMetricChart
                title="CPU"
                metrics={cpu}
            />

            <LineMetricChart
                title="RAM"
                metrics={ram}
            />

            <LineMetricChart
                title="Disk"
                metrics={disk}
            />
        </div>
    );
}

export default Monitoring;