type MetricMode = "percent" | "value";


interface MetricToggleProps {
    mode: MetricMode;
    setMode: React.Dispatch<React.SetStateAction<MetricMode>>;
}

function MetricToggle({
    mode,
    setMode,
}: MetricToggleProps) {
    return (
        <div className="flex rounded-lg bg-zinc-800 p-1">
            <button
                type="button"
                onClick={() => setMode("percent")}
                className={`
                    rounded-md px-3 py-1 text-sm transition
                    ${mode === "percent"
                        ? "bg-zinc-600 text-white"
                        : "text-zinc-400 hover:text-white"
                    }
                `}
            >
                %
            </button>

            <button
                type="button"
                onClick={() => setMode("value")}
                className={`
                    rounded-md px-3 py-1 text-sm transition
                    ${mode === "value"
                        ? "bg-zinc-600 text-white"
                        : "text-zinc-400 hover:text-white"
                    }
                `}
            >
                Значение
            </button>
        </div>
    );
}

export default MetricToggle

