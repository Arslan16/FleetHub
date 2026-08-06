interface DefaultButtonProps {
    children: React.ReactNode;
    onClick: () => void;
}

function DefaultButton({ children, onClick }: DefaultButtonProps) {
    return (
        <button
            className="
                rounded-xl
                px-6
                py-2

                default-accent

                border
                border-zinc-700
                hover:border-zinc-600

                text-zinc-100
                font-medium

                shadow-lg
                shadow-black/30

                transition-all
                duration-200

                hover:-translate-y-px
                active:translate-y-0
                active:scale-[0.98]

                cursor-pointer
            "
            onClick={onClick}
        >
            {children}
        </button>
    );
}

export default DefaultButton;