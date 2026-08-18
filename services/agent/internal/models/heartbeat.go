package models

type ResourceMetric struct {
	Percent float64 `json:"percent"`
	Value   any     `json:"value"`
}

type Heartbeat struct {
	CPU  ResourceMetric `json:"cpu"`
	RAM  ResourceMetric `json:"ram"`
	Disk ResourceMetric `json:"disk"`
}

func CreateMetricsModel(
	ramPercent float64, ramValue int64,
	cpuPercent float64, cpuValue float64,
	diskPercent float64, diskValue int64,
) Heartbeat {
	return Heartbeat{
		CPU: ResourceMetric{
			Percent: cpuPercent,
			Value:   cpuValue,
		},
		RAM: ResourceMetric{
			Percent: ramPercent,
			Value:   ramValue,
		},
		Disk: ResourceMetric{
			Percent: diskPercent,
			Value:   diskValue,
		},
	}
}
