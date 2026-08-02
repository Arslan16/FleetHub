package main

import (
	"fmt"
	"os"

	"gopkg.in/yaml.v3"

	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

const (
	ConfigDir  = "/etc/fleethub-agent"
	ConfigPath = ConfigDir + "/config.yaml"
)

const DefaultConfig = `
server:
  url: "http://fleethub.local/agent-gateway/api"

agent:
  token: ""
  registered: false
`

func SaveConfig(config models.AgentConfig) error {
	data, err := yaml.Marshal(config)
	if err != nil {
		return err
	}

	return os.WriteFile(
		ConfigPath,
		data,
		0644,
	)
}

func ReadConfig() (models.AgentConfig, error) {
	var config models.AgentConfig
	rawConfigData, err := os.ReadFile(ConfigPath)
	if err != nil {
		err = os.MkdirAll("/etc/fleethub-agent", 0755)
		if err != nil {
			return config, err
		}

		err = os.WriteFile(
			ConfigPath,
			[]byte(DefaultConfig),
			0644,
		)
		if err != nil {
			return config, err
		}
		rawConfigData, err = os.ReadFile(ConfigPath)
		if err != nil {
			return config, err
		}
		fmt.Println("Config created")
	}
	err = yaml.Unmarshal(rawConfigData, &config)
	return config, err
}
