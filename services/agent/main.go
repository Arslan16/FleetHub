package main

import (
	"fmt"
	"os"
	"time"

	"gitverse.ru/Arslan16/FleetHub/services/agent/collector"
	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func runMainCycle(config models.AgentConfig) {
	for {
		ram, err := collector.GetRAMMemoryUsage()
		if err != nil {
			fmt.Println("RAM error:", err)
			continue
		}

		cpu, err := collector.GetCPUUsage()

		if err != nil {
			fmt.Println("CPU Error: ", err)
			continue
		}
		disk, err := collector.GetDiskUsage()
		if err != nil {
			fmt.Println("Disk Error: ", err)
			continue
		}

		metrics := models.HeartbeatPercentage{
			RAMPercent:  ram,
			CPUPercent:  cpu,
			DiskPercent: disk,
		}
		err = SendMetrics(metrics, config.ServerData.ApiUrl)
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
	checkEnoughArgs(2, "Not Enough Arguments! Avalaible Commands: init, run")
	config, err := ReadConfig()
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}

	switch os.Args[1] {
	case "init":
		checkEnoughArgs(3, "Wrong number of arguments! use: fleethub-agent init <your-registration-token>")
		token := os.Args[2]
		err = SendRegistrationRequest(config, token)
		if err == nil {
			config.AgentData.Token = token
			config.AgentData.Registered = true
			if err := SaveConfig(config); err != nil {
				fmt.Println(err)
				os.Exit(1)
			}
		}

	case "run":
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
