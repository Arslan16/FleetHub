package app

import (
	"fmt"

	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/config"
	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/models"
	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/sender"
)

func Init(token string, apiURL string, configData models.AgentConfig) error {

	if apiURL != "" {
		configData.ServerData.ApiUrl = apiURL
	}

	registrationData := models.CreateRegistrationRequestModel(token)
	err := sender.SendRegistrationRequest(configData, registrationData)
	if err != nil {
		fmt.Println(err)
		return err
	}

	configData.AgentData.Token = token
	configData.AgentData.Registered = true

	err = config.SaveConfig(configData)
	fmt.Println(err)
	return err
}
