package collector

import "github.com/shirou/gopsutil/v4/cpu"

func GetCPUUsage() (float64, error) {

	usage, err := cpu.Percent(0, false)
	if err != nil {
		return 0, err
	}

	return usage[0], nil
}

func GetCPUFrequency() (float64, error) {
	info, err := cpu.Info()
	if err != nil {
		return 0, err
	}

	if len(info) == 0 {
		return 0, nil
	}

	return float64(info[0].Mhz) / 1000, nil
}
