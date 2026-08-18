import {
    CartesianGrid,
    Line,
    LineChart,
    ResponsiveContainer,
    Tooltip,
    XAxis,
    YAxis,
} from "recharts";

import type { LineMetricChartProps } from "../../../../../types/metrics";
import { useId } from "react";

function getNiceDomain(values: number[]): [number, number] {
    if (values.length === 0) {
        return [0, 1];
    }

    const min = Math.min(...values);
    const max = Math.max(...values);

    if (min === max) {
        const padding = Math.max(Math.abs(min) * 0.1, 1);

        return [
            Math.max(0, min - padding),
            max + padding,
        ];
    }

    const range = max - min;

    const roughStep = range / 5;

    const magnitude = Math.pow(
        10,
        Math.floor(Math.log10(roughStep))
    );

    const normalized = roughStep / magnitude;

    let niceStep: number;

    if (normalized <= 1) {
        niceStep = 1;
    } else if (normalized <= 2) {
        niceStep = 2;
    } else if (normalized <= 5) {
        niceStep = 5;
    } else {
        niceStep = 10;
    }

    niceStep *= magnitude;

    const domainMin = Math.max(
        0,
        Math.floor(min / niceStep) * niceStep
    );

    const domainMax =
        Math.ceil(max / niceStep) * niceStep;

    return [domainMin, domainMax];
}

export function bytesToMB(bytes: number): number {
    return Number(bytes / (1024 * 1024));
}

function LineMetricChart({
    metrics,
    title,
    mode,
    unit = "%",
}: LineMetricChartProps) {
    const LineGradieid = `luxeLineStroke-${useId()}`;
    const data = metrics.map((metric) => (
    {
        time: new Date(metric.created_at).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
        }),
        value: mode === "percent"
            ? metric.data.percent
            : bytesToMB(metric.data.value),
    }));
    const valueDomain = getNiceDomain(
        data.map(item => item.value)
    );
    return (
        <div className="w-full min-w-0 rounded-xl border border-white/5 bg-black/20 p-4">

            <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%" debounce={50}>
                    <LineChart
                        data={data}
                        margin={{
                            top: 5,
                            right: 10,
                            left: 0,
                            bottom: 5,
                        }}
                    >
                        <defs>
                            <linearGradient
                                id={LineGradieid}
                                gradientUnits="userSpaceOnUse"
                                x1="0"
                                y1="0"
                                x2="100%"
                                y2="0"
                            >
                                <stop offset="0%" stopColor="#f3cd8a" />
                                <stop offset="100%" stopColor="#e3b567" />
                            </linearGradient>
                        </defs>

                        <CartesianGrid
                            strokeDasharray="3 3"
                            stroke="rgba(255,255,255,0.06)"
                            vertical={false}
                        />

                        <XAxis
                            dataKey="time"
                            tick={{
                                fill: "#71717a",
                                fontSize: 11,
                                fontFamily: "JetBrains Mono, monospace",
                            }}
                            axisLine={false}
                            tickLine={false}
                        />

                        <YAxis
                            domain={
                                mode === "percent"
                                    ? [0, 100]
                                    : valueDomain
                            }
                            tickCount={6}
                            tick={{
                                fill: "#71717a",
                                fontSize: 11,
                                fontFamily: "JetBrains Mono, monospace",
                            }}
                            axisLine={false}
                            tickLine={false}
                            tickFormatter={(value) =>
                                mode === "percent"
                                    ? `${value}%`
                                    : `${Number(value).toFixed(0)}${unit}`
                            }
                        />

                        <Tooltip
                            contentStyle={{
                                backgroundColor: "#12151c",
                                border: "1px solid rgba(227,181,103,0.25)",
                                borderRadius: "10px",
                                boxShadow: "0 12px 30px -12px rgba(0,0,0,0.7)",
                            }}
                            labelStyle={{
                                color: "#e3b567",
                                fontWeight: 600,
                            }}
                            itemStyle={{
                                color: "#f4f4f5",
                            }}
                            formatter={(value) => [
                                `${Number(value).toFixed(2)}${mode === "percent" ? "%" : unit}`,
                                title,
                            ]}
                        />

                        <Line
                            type="monotone"
                            dataKey="value"
                            stroke={`url(#${LineGradieid})`}
                            strokeWidth={2.5}
                            dot={false}
                            isAnimationActive={false}
                            activeDot={{
                                r: 5,
                                fill: "#f3cd8a",
                                stroke: "#201302",
                                strokeWidth: 2,
                            }}
                        />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}

export default LineMetricChart;
