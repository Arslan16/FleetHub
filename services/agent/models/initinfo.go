package models

type RegisterRequest struct {
	Hostname string `json:"hostname"`
	OS       string `json:"os"`
	Cores    int    `json:"cores"`
}
