package models

import "gitverse.ru/Arslan16/FleetHub/services/agent/internal/collector"

type RegisterRequest struct {
	Token           string  `json:"token"`
	OS              string  `json:"os"`
	RamTotal        int64   `json:"ram_total"`
	DiskTotal       int64   `json:"disk_total"`
	CPUCoresTotal   int     `json:"cpu_cores"`
	CPUMaxFrequency float64 `json:"cpu_max_frequency"`
}

func CreateRegistrationRequestModel(token string) RegisterRequest {
	osName := collector.GetOS()

	ramTotal, err := collector.GetRAMTotal()
	if err != nil {
		ramTotal = 0
	}
	diskTotal, err := collector.GetDiskTotal()
	if err != nil {
		diskTotal = 0
	}
	cpuCoresTotal, err := collector.GetCPUCores()
	if err != nil {
		cpuCoresTotal = 0
	}
	cpuMaxFrequency, err := collector.GetCPUMaxFrequency()

	return RegisterRequest{
		Token:           token,
		OS:              osName,
		RamTotal:        ramTotal,
		DiskTotal:       diskTotal,
		CPUCoresTotal:   cpuCoresTotal,
		CPUMaxFrequency: cpuMaxFrequency,
	}
}
