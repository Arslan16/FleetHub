import { useEffect, useState, useRef } from "react";

import { getMetrics } from "../../../../../api/monitoring";
import { useServer } from "../../../../../context/ServerContext";
import MonitoringSection from "./MonitoringSection";

import type { Metric } from "../../../../../types/metrics";
import { useAgent } from "../../../../../context/AgentContex";
import { bytesToMB } from "./LineChart";


function Monitoring() {
    const { server } = useServer();
    if (server == null) return <></>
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

    return (
        <div className="flex flex-col gap-4">
            <MonitoringSection
                title="CPU"
                metrics={metrics}
                code="cpu"
                valueUnit="GHz"
                total={server.static.cpu_max_frequency_ghz ?? 0.0}
            />

            <MonitoringSection
                title="RAM"
                metrics={metrics}
                code="ram"
                valueUnit="MB"
                total={bytesToMB(server.static.ram_total_bytes)}
            />

            <MonitoringSection
                title="DISK"
                metrics={metrics}
                code="disk"
                valueUnit="MB"
                total={bytesToMB(server.static.disk_total_bytes)}
            />
        </div>
    );
}

export default Monitoring;