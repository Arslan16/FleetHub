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
            : metric.data.value,
    }));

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
                                    : [
                                        (dataMin: number) => (dataMin === undefined ? 0 : dataMin - Math.max(1, Math.abs(dataMin) * 0.05)),
                                        (dataMax: number) => (dataMax === undefined ? 1 : dataMax + Math.max(1, Math.abs(dataMax) * 0.05)),
                                    ]
                            }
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
                                    : `${value}${unit}`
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
                                `${value}${unit}`,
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
