package models

type Heartbeat struct {
	CPU float64 `json:"cpu"`
	RAM float64 `json:"ram"`
}

type HeartbeatPercentage struct {
	CPUPercent  float64 `json:"cpu_percent"`
	RAMPercent  float64 `json:"ram_percent"`
	DiskPercent float64 `json:"disk_percent"`
}
