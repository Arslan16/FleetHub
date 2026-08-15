import { Server, Plus, Settings, Bell } from "lucide-react";
import { usePage } from "../context/PageContext";


function RailButton({
    active,
    onClick,
    title,
    disabled,
    children,
}: {
    active?: boolean;
    onClick: () => void;
    title: string;
    disabled?: boolean;
    children: React.ReactNode;
}) {
    return (
        <button
            type="button"
            title={title}
            disabled={disabled}
            onClick={onClick}
            className={`
                group relative flex h-11 w-11 items-center justify-center rounded-xl
                transition-all duration-200
                ${disabled ? "cursor-default text-zinc-700" : "cursor-pointer text-zinc-400 hover:text-zinc-100 hover:bg-white/5"}
                ${active
                    ? "bg-gradient-to-b from-[#e3b567]/25 to-[#e3b567]/5 text-[#f3cd8a] border border-[#e3b567]/40 shadow-[0_0_18px_-6px_rgba(227,181,103,0.6)]"
                    : "border border-transparent"
                }
            `}
        >
            { active && (
                <span className="absolute -left-2.5 h-5 w-[3px] rounded-full bg-gradient-to-b from-[#f3cd8a] to-[#a97d34]" />
            )}
            { children }
        </button>
    );
}

export default function NavRail() {
    const { page, setPage } = usePage();

    return (
        <div
            className="
                sticky top-30
                flex h-fit flex-col items-center gap-2
                ml-10 py-5 px-2.5
                rounded-2xl
                luxe-panel panel-glow
            "
        >
            <div className="mb-1 h-8 w-8 rounded-lg bg-gradient-to-br from-[#f3cd8a]/20 to-transparent border border-[#e3b567]/25 flex items-center justify-center">
                <div className="h-2 w-2 rounded-full bg-[#e3b567]" />
            </div>

            <div className="luxe-divider w-7 mb-1" />

            <RailButton
                title="Серверы"
                active={page === "servers" || page === "single_server"}
                onClick={() => setPage("servers")}
            >
                <Server size={19} />
            </RailButton>

            <RailButton
                title="Добавить сервер"
                active={page === "add_server"}
                onClick={() => setPage("add_server")}
            >
                <Plus size={19} />
            </RailButton>

            <div className="my-1 h-px w-7 bg-white/10" />

            <RailButton title="Уведомления" disabled onClick={() => {}}>
                <Bell size={18} />
            </RailButton>

            <RailButton title="Настройки" disabled onClick={() => {}}>
                <Settings size={18} />
            </RailButton>
        </div>
    );
}
