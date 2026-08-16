package models

type ResourceMetric struct {
	Percent float64 `json:"percent"`
	Value   float64 `json:"value"`
}

type Heartbeat struct {
	CPU  ResourceMetric `json:"cpu"`
	RAM  ResourceMetric `json:"ram"`
	Disk ResourceMetric `json:"disk"`
}
