package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"

	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func SendMetrics(metrics models.HeartbeatPercentage, apiURL string) error {

	jsonData, err := json.Marshal(metrics)
	if err != nil {
		fmt.Println("JSON error:", err)
		return err
	}

	_, err = http.Post(
		apiURL+"/heartbeat",
		"application/json",
		bytes.NewReader(jsonData),
	)
	fmt.Println("Отправлены данные: ", metrics)
	return err
}

func SendRegistrationRequest(config models.AgentConfig, token string) error {
	jsonData, err := json.Marshal(map[string]string{"token": token})
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	fmt.Println("API: ", config.ServerData.ApiUrl)
	response, err := http.Post(config.ServerData.ApiUrl+"/register", "application/json", bytes.NewReader(jsonData))

	if err != nil {
		fmt.Println(`Agent Registration Failed: `, err)
		os.Exit(1)
	}
	defer response.Body.Close()

	body, err := io.ReadAll(response.Body)
	if err != nil {
		return err
	}

	switch response.StatusCode {
	case http.StatusOK:
		fmt.Println("Agent Registration Successful!")

	case http.StatusConflict:
		fmt.Println("Agent already registered")

	case http.StatusUnauthorized:
		fmt.Println("Invalid or expired token")

	default:
		fmt.Println("Registration failed:", response.StatusCode, string(body))
	}
	return err
}
