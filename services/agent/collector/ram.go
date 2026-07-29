package collector

import (
	"github.com/shirou/gopsutil/v4/mem"
)

func GetRAMMemoryUsage() (float64, error) {
	info, err := mem.VirtualMemory()
	if err != nil {
		return 0, err
	}
	return info.UsedPercent, err
}
