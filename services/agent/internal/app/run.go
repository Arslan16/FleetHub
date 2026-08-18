package app

import (
	"context"
	"fmt"
	"time"

	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/collector"
	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/models"
	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/sender"
)

func runIteration(config models.AgentConfig) {
	ramPercent, ramValueBytes, err := collector.GetRAMMemoryUsage()
	if err != nil {
		fmt.Println("RAM error:", err)
		return
	}

	cpuPercent, err := collector.GetCPUUsage()
	if err != nil {
		fmt.Println("CPU error:", err)
		return
	}

	cpuValue, err := collector.GetCPUFrequency()
	if err != nil {
		fmt.Println("CPU frequency error:", err)
		return
	}

	diskPercent, diskValue, err := collector.GetDiskUsage()
	if err != nil {
		fmt.Println("Disk error:", err)
		return
	}

	metrics := models.CreateMetricsModel(
		ramPercent,
		ramValueBytes,
		cpuPercent,
		cpuValue,
		diskPercent,
		diskValue,
	)

	if err := sender.SendMetrics(metrics, config); err != nil {
		fmt.Println("Send metrics error:", err)
	}
}

func Run(ctx context.Context, config models.AgentConfig) error {
	if config.AgentData.Token == "" {
		return fmt.Errorf("agent does not have an authorization token")
	}

	ticker := time.NewTicker(10 * time.Second)
	defer ticker.Stop()

	for {
		select {
		case <-ctx.Done():
			return nil

		case <-ticker.C:
			runIteration(config)
		}
	}
}
