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
        <div className="flex rounded-lg bg-black/25 border border-white/5 p-1">
            <button
                type="button"
                onClick={() => setMode("percent")}
                className={`
                    rounded-md px-3 py-1 text-sm font-medium transition
                    ${mode === "percent"
                        ? "bg-gradient-to-b from-[#f3cd8a] to-[#e3b567] text-[#201302] shadow-sm"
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
                    rounded-md px-3 py-1 text-sm font-medium transition
                    ${mode === "value"
                        ? "bg-gradient-to-b from-[#f3cd8a] to-[#e3b567] text-[#201302] shadow-sm"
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
