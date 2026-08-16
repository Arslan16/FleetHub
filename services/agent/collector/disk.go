package collector

import "github.com/shirou/gopsutil/v4/disk"

func GetDiskUsage() (usedPercent float64, usedGB float64, err error) {
	usage, err := disk.Usage("/")
	if err != nil {
		return 0, 0, err
	}

	const gb = 1024 * 1024 * 1024

	usedGB = float64(usage.Used) / gb

	return usage.UsedPercent, usedGB, nil
}
