export interface Metric {
    created_at: string;
    code: string;
    value: number;
}

export interface LineMetricChartProps {
    metrics: Metric[];
    title: string;
    unit?: string;
}


export type MetricMode =
    | "percent"
    | "value"
