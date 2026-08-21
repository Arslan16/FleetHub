import { useState } from "react";
import { ChevronRight, Cpu, MemoryStick, HardDrive, Gauge } from "lucide-react";

import type { Metric, MetricMode } from "../../../../../types/metrics";
import LineMetricChart, { bytesToMB } from "./LineChart";
import MetricToggle from "./MonitoringToogle";


function getSectionIcon(title: string) {
    const value = title.toLowerCase();

    if (value.includes("cpu")) return <Cpu size={16} />;
    if (value.includes("ram")) return <MemoryStick size={16} />;
    if (value.includes("disk")) return <HardDrive size={16} />;

    return <Gauge size={16} />;
}


interface MonitoringSectionProps {
    title: string;
    metrics: Metric[];
    code: string;
    valueUnit: string;
    total: number
}


function MonitoringSection({title, metrics, code, valueUnit, total}: MonitoringSectionProps) {
    const [open, setOpen] = useState(false);
    const [mode, setMode] = useState<MetricMode>("percent");

    const filteredMetrics = metrics.filter(
        metric => metric.code === code
    );

    const latest = filteredMetrics.at(-1);

    return (
        <div className="luxe-card w-full overflow-hidden rounded-2xl">
            <div className="flex items-center justify-between gap-4 px-5 py-4">
                <button
                    type="button"
                    onClick={() => setOpen(prev => !prev)}
                    className="flex flex-1 items-center gap-3 text-left"
                >
                    <ChevronRight
                        size={16}
                        className={`text-zinc-500 transition-transform duration-200 ${
                            open ? "rotate-90" : ""
                        }`}
                    />

                    <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#e3b567]/10 border border-[#e3b567]/20 default-text-accent">
                        {getSectionIcon(title)}
                    </span>

                    <span className="font-display font-semibold text-zinc-100">
                        {title}
                    </span>

                    {latest && (
                        <span className="font-mono-luxe text-sm text-zinc-400">
                            {mode === "percent"
                                ? `${latest.data.percent.toFixed(2)}%`
                                : `${valueUnit === "GHz" ? latest.data.value : bytesToMB(latest.data.value).toFixed(2)} ${valueUnit}`}
                        </span>
                    )}
                </button>

                <MetricToggle
                    mode={mode}
                    setMode={setMode}
                />
            </div>

            {open && (
                <div className="border-t border-white/5 p-4">
                    <LineMetricChart
                        key={`${code}-${mode}`}
                        title={title}
                        metrics={filteredMetrics}
                        mode={mode}
                        unit={mode === "percent" ? "%" : valueUnit}
                        total={total}
                    />
                </div>
            )}
        </div>
    );
}

export default MonitoringSection;
