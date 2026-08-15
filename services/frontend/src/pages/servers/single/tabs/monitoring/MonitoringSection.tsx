import { useState } from "react";

import type { Metric, MetricMode } from "../../../../../types/metrics";
import LineMetricChart from "./LineChart";
import MetricToggle from "./MonitoringToogle";


function MonitoringSection({
    title,
    metrics,
    percentCode,
    valueCode,
    valueUnit,
}: {
    title: string;
    metrics: Metric[];
    percentCode: string;
    valueCode: string;
    valueUnit: string;
}) {
    const [open, setOpen] = useState(false);
    const [mode, setMode] = useState<MetricMode>("percent");

    const code = mode === "percent"
        ? percentCode
        : valueCode;

    const filteredMetrics = metrics.filter(
        metric => metric.code === code
    );

    return (
        <div className="w-full overflow-hidden rounded-xl border border-zinc-700">
            <div className="flex items-center justify-between px-4 py-3">
                <button
                    type="button"
                    onClick={() => setOpen(prev => !prev)}
                    className="flex items-center gap-3 font-semibold"
                >
                    <span>
                        {open ? "▼" : "▶"}
                    </span>

                    <span>{title}</span>
                </button>

                <MetricToggle
                    mode={mode}
                    setMode={setMode}
                />
            </div>

            {open && (
                <div className="border-t border-zinc-700 p-4">
                    <LineMetricChart
                        title={title}
                        metrics={filteredMetrics}
                        unit={mode === "percent" ? "%" : valueUnit}
                    />
                </div>
            )}
        </div>
    );
}

export default MonitoringSection;