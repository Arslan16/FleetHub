package models

type AgentConfig struct {
	ServerData struct {
		ApiUrl string `yaml:"url"`
	} `yaml:"server"`
	AgentData struct {
		Token      string `yaml:"token"`
		Registered bool   `yaml:"registered"`
	} `yaml:"agent"`
}
