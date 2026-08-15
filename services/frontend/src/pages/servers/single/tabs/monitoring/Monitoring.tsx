import { useEffect, useState, useRef } from "react";

import { getMetrics } from "../../../../../api/monitoring";
import { useServer } from "../../../../../context/ServerContext";
import MonitoringSection from "./MonitoringSection";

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

    return (
        <div className="flex flex-col gap-4">
            <MonitoringSection
                title="CPU"
                metrics={metrics}
                percentCode="cpu_percent"
                valueCode="cpu_value"
                valueUnit="%"
            />

            <MonitoringSection
                title="RAM"
                metrics={metrics}
                percentCode="ram_percent"
                valueCode="ram_value"
                valueUnit="MB"
            />

            <MonitoringSection
                title="DISK"
                metrics={metrics}
                percentCode="disk_percent"
                valueCode="disk_value"
                valueUnit="GB"
            />
        </div>
    );
}

export default Monitoring;