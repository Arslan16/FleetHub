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

function LineMetricChart({
    metrics,
    title,
    unit = "%",
}: LineMetricChartProps) {
    const data = metrics.map((metric) => ({
        time: new Date(metric.created_at).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
        }),
        value: metric.value,
    }));

    return (
        <div className="w-full min-w-0 rounded-xl border border-gray-700 bg-gray-900 p-4">
            <h3 className="mb-4 text-lg font-semibold text-gray-100">
                {title}
            </h3>

            <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart
                        data={data}
                        margin={{
                            top: 5,
                            right: 10,
                            left: 0,
                            bottom: 5,
                        }}
                    >
                        <CartesianGrid
                            strokeDasharray="3 3"
                            stroke="#374151"
                            vertical={false}
                        />

                        <XAxis
                            dataKey="time"
                            tick={{
                                fill: "#9ca3af",
                                fontSize: 12,
                            }}
                            axisLine={false}
                            tickLine={false}
                        />

                        <YAxis
                            domain={[0, 100]}
                            tick={{
                                fill: "#9ca3af",
                                fontSize: 12,
                            }}
                            axisLine={false}
                            tickLine={false}
                            tickFormatter={(value) => `${value}%`}
                        />

                        <Tooltip
                            contentStyle={{
                                backgroundColor: "#111827",
                                border: "1px solid #374151",
                                borderRadius: "8px",
                            }}
                            labelStyle={{
                                color: "#9ca3af",
                            }}
                            formatter={(value) => [
                                `${value}${unit}`,
                                title,
                            ]}
                        />

                        <Line
                            type="monotone"
                            dataKey="value"
                            stroke="#38bdf8"
                            strokeWidth={3}
                            dot={false}
                            activeDot={{
                                r: 5,
                            }}
                        />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}

export default LineMetricChart;
