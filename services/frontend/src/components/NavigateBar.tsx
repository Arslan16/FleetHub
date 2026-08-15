import { Crown } from "lucide-react";
import { useUser } from "../context/UserContext";


export default function NavigateBar () {
    const { user } = useUser();
    return (
        <>
        <div className="luxe-panel panel-glow flex flex-row items-center my-15 mx-10 h-16 rounded-2xl px-6">

            <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#f3cd8a] via-[#e3b567] to-[#a97d34] shadow-[0_8px_20px_-6px_rgba(227,181,103,0.6)]">
                    <Crown size={17} className="text-[#201302]" />
                </div>

                <div className="leading-tight">
                    <div className="font-display font-extrabold tracking-tight text-lg luxe-shimmer-text">
                        FleetHub
                    </div>
                    <div className="luxe-kicker !text-[0.58rem] !tracking-[0.18em] text-zinc-500">
                        Infrastructure Control
                    </div>
                </div>
            </div>

            <div className="ml-auto flex items-center gap-3">
                <div className="hidden sm:flex flex-col items-end leading-tight">
                    <span className="text-[0.65rem] uppercase tracking-[0.16em] text-zinc-500">
                        Учётная запись
                    </span>
                    <span className="font-display font-semibold default-text-accent">
                        { user?.login }
                    </span>
                </div>

                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-br from-[#2a2f3a] to-[#14161c] border border-[#e3b567]/30 font-display font-bold text-[#f3cd8a]">
                    { user?.login ? user.login.charAt(0).toUpperCase() : "?" }
                </div>
            </div>

        </div>
        </>
    )
}
