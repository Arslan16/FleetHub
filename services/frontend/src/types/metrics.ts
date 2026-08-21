export interface Metric {
    created_at: string;
    code: string;
    data: {
        percent: number,
        value: number
    };
}

export type MetricMode =
    | "percent"
    | "value"

export interface LineMetricChartProps {
    metrics: Metric[];
    title: string;
    mode: MetricMode;
    unit: string;
    total: number
}
