package collector

import (
	"os"

	"github.com/shirou/gopsutil/v4/disk"
)

func GetDiskUsage() (usedPercent float64, usedGB int64, err error) {
	usage, err := disk.Usage("/")
	if err != nil {
		return 0, 0, err
	}

	used := int64(usage.Used)

	return usage.UsedPercent, used, nil
}

func GetDiskTotal() (totalGB int64, err error) {
	path, err := os.Getwd()
	if err != nil {
		return 0, err
	}

	usage, err := disk.Usage(path)
	if err != nil {
		return 0, err
	}

	return int64(usage.Total), nil
}
