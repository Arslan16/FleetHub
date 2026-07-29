package collector

import "github.com/shirou/gopsutil/v4/cpu"

func GetCPUUsage() (float64, error) {

	usage, err := cpu.Percent(0, false)
	if err != nil {
		return 0, err
	}

	return usage[0], nil
}
