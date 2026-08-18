package main

import (
	"context"
	"flag"
	"fmt"
	"os"
	"os/signal"
	"syscall"

	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/app"
	"gitverse.ru/Arslan16/FleetHub/services/agent/internal/config"
)

func checkEnoughArgs(needArgs int, message string) {
	if len(os.Args) < needArgs {
		fmt.Println(message)
		os.Exit(1)
	}
}

func main() {
	checkEnoughArgs(2, "Not Enough Arguments! Available Commands: init, run")

	configData, err := config.ReadConfig()
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}

	switch os.Args[1] {
	case "init":
		checkEnoughArgs(
			3,
			"Wrong number of arguments! use: fleethub-agent init <your-registration-token> [--url <api-url>]",
		)

		initFlags := flag.NewFlagSet("init", flag.ExitOnError)

		apiURL := initFlags.String("url", "", "FleetHub API URL")

		if err := initFlags.Parse(os.Args[3:]); err != nil {
			fmt.Println(err)
			os.Exit(1)
		}
		if err := app.Init(
			os.Args[2],
			*apiURL,
			configData,
		); err != nil {
			fmt.Println(err)
			os.Exit(1)
		}

	case "run":
		runFlags := flag.NewFlagSet("run", flag.ExitOnError)

		if err := runFlags.Parse(os.Args[2:]); err != nil {
			fmt.Println(err)
			os.Exit(1)
		}

		ctx, stop := signal.NotifyContext(
			context.Background(),
			os.Interrupt,
			syscall.SIGTERM,
		)
		defer stop()

		if err := app.Run(ctx, configData); err != nil {
			fmt.Println(err)
			os.Exit(1)
		}

	default:
		fmt.Println("Unknown command:", os.Args[1])
		os.Exit(1)
	}
}
