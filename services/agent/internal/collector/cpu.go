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

func GetCPUCores() (int, error) {
	cores, err := cpu.Counts(true)
	if err != nil {
		return 0, err
	}

	return cores, nil
}

func GetCPUMaxFrequency() (float64, error) {
	info, err := cpu.Info()
	if err != nil {
		return 0, err
	}

	if len(info) == 0 {
		return 0, nil
	}

	var maxMhz float64

	for _, cpu := range info {
		if cpu.Mhz > maxMhz {
			maxMhz = cpu.Mhz
		}
	}

	return maxMhz / 1000, nil
}
