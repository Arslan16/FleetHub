package collector

import (
	"github.com/shirou/gopsutil/v4/mem"
)

func GetRAMMemoryUsage() (float64, float64, error) {
	info, err := mem.VirtualMemory()
	if err != nil {
		return 0, 0, err
	}

	usedMB := float64(info.Used) / 1024 / 1024

	return info.UsedPercent, usedMB, nil
}
