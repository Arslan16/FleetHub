package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"

	"gitverse.ru/Arslan16/FleetHub/services/agent/collector"
	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func NewRequest(method, url string, body io.Reader, token string) (*http.Request, error) {
	req, err := http.NewRequest(method, url, body)
	if err != nil {
		return nil, err
	}

	req.Header.Set("Authorization", "Bearer "+token)
	req.Header.Set("Content-Type", "application/json")

	return req, nil
}

func SendMetrics(metrics models.HeartbeatPercentage, config models.AgentConfig) error {
	jsonData, err := json.Marshal(metrics)
	if err != nil {
		fmt.Println("JSON error:", err)
		return err
	}
	request, err := NewRequest(
		"POST",
		config.ServerData.ApiUrl+"/heartbeat",
		bytes.NewReader(jsonData),
		config.AgentData.Token,
	)
	if err != nil {
		return err
	}
	resp, err := (&http.Client{}).Do(request)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	switch resp.StatusCode {
	case http.StatusUnauthorized,
		http.StatusNotFound,
		http.StatusBadRequest:
		panic("Agent Unauthorized! Stop sending cycle!")
	case http.StatusServiceUnavailable:
		time.Sleep(30 * time.Second)
	}

	fmt.Println("Sended Data: ", metrics)
	return nil
}

func SendRegistrationRequest(config models.AgentConfig, token string) error {
	osName := collector.GetOS()
	jsonData, err := json.Marshal(map[string]string{"token": token, "os": osName})
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	fmt.Println("API: ", config.ServerData.ApiUrl)
	response, err := http.Post(
		config.ServerData.ApiUrl+"/register",
		"application/json",
		bytes.NewReader(jsonData),
	)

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
