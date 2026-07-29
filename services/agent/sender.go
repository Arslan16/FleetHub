package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"

	"gitverse.ru/Arslan16/FleetHub/services/agent/models"
)

func SendMetrics(metrics models.HeartbeatPercentage, apiURL string) error {

	jsonData, err := json.Marshal(metrics)
	if err != nil {
		fmt.Println("JSON error:", err)
		return err
	}

	_, err = http.Post(
		apiURL,
		"application/json",
		bytes.NewReader(jsonData),
	)
	return err
}
