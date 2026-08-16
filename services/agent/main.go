package main

import (
	"flag"
	"fmt"
	"os"
	"time"

	"gitverse.ru/Arslan16/FleetHub/services/agent/collector"
	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func createMetricsModel(
	ramPercent, ramValue float64,
	cpuPercent, cpuValue float64,
	diskPercent, diskValue float64,
) models.Heartbeat {
	return models.Heartbeat{
		CPU: models.ResourceMetric{
			Percent: cpuPercent,
			Value:   cpuValue,
		},
		RAM: models.ResourceMetric{
			Percent: ramPercent,
			Value:   ramValue,
		},
		Disk: models.ResourceMetric{
			Percent: diskPercent,
			Value:   diskValue,
		},
	}
}

func runMainCycle(config models.AgentConfig) {
	for {
		ramPercent, ramValue, err := collector.GetRAMMemoryUsage()
		if err != nil {
			fmt.Println("RAM error:", err)
			continue
		}

		cpuPercent, err := collector.GetCPUUsage()

		if err != nil {
			fmt.Println("CPU Error: ", err)
			continue
		}

		cpuValue, err := collector.GetCPUFrequency()

		if err != nil {
			fmt.Println("CPU Error: ", err)
			continue
		}

		diskPercent, diskValue, err := collector.GetDiskUsage()
		if err != nil {
			fmt.Println("Disk Error: ", err)
			continue
		}

		metrics := createMetricsModel(
			ramPercent, ramValue,
			cpuPercent, cpuValue,
			diskPercent, diskValue,
		)
		err = SendMetrics(metrics, config)
		if err != nil {
			fmt.Println("Send Metrics Error: ", err)
		}
		time.Sleep(10 * time.Second)
	}
}

func checkEnoughArgs(needArgs int, message string) {
	if len(os.Args) < needArgs {
		fmt.Println(message)
		os.Exit(1)
	}
}

func main() {
	checkEnoughArgs(2, "Not Enough Arguments! Available Commands: init, run")

	config, err := ReadConfig()
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}

	switch os.Args[1] {
	case "init":
		checkEnoughArgs(
			3,
			"Wrong number of arguments! use: fleethub-agent init <your-registration-token>",
		)

		token := os.Args[2]

		err = SendRegistrationRequest(config, token)
		if err != nil {
			fmt.Println(err)
			os.Exit(1)
		}

		config.AgentData.Token = token
		config.AgentData.Registered = true

		if err := SaveConfig(config); err != nil {
			fmt.Println(err)
			os.Exit(1)
		}

	case "run":
		runFlags := flag.NewFlagSet("run", flag.ExitOnError)

		url := runFlags.String(
			"url",
			"",
			"FleetHub URL",
		)

		runFlags.Parse(os.Args[2:])

		if *url != "" {
			config.ServerData.ApiUrl = *url
		}

		if config.AgentData.Token == "" {
			fmt.Println("Агент не имеет авторизационного токена!")
			os.Exit(1)
		}

		runMainCycle(config)

	default:
		fmt.Println("Unknown command:", os.Args[1])
		os.Exit(1)
	}
}
