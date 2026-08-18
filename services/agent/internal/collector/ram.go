package collector

import (
	"github.com/shirou/gopsutil/v4/mem"
)

func GetRAMMemoryUsage() (float64, int64, error) {
	info, err := mem.VirtualMemory()
	if err != nil {
		return 0, 0, err
	}

	usedBytes := int64(info.Used)

	return info.UsedPercent, usedBytes, nil
}

func GetRAMTotal() (int64, error) {
	info, err := mem.VirtualMemory()
	if err != nil {
		return 0, err
	}

	totalBytes := int64(info.Total)

	return totalBytes, nil
}
