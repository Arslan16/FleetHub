package main

import (
	"fmt"
	"os"
	"time"

	"gitverse.ru/Arslan16/FleetHub/services/agent/collector"
	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func main() {

	apiURL := os.Getenv("FLEET_API_URL")
	for {

		ram, err := collector.GetRAMMemoryUsage()
		if err != nil {
			fmt.Println("RAM error:", err)
			continue
		}

		cpu, err := collector.GetCPUUsage()

		disk, err := collector.GetDiskUsage()

		metrics := models.HeartbeatPercentage{
			RAMPercent:  ram,
			CPUPercent:  cpu,
			DiskPercent: disk,
		}
		SendMetrics(metrics, apiURL)

		fmt.Println(metrics)
		time.Sleep(10 * time.Second)
	}
}
