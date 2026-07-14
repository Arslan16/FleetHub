interface DefaultButtonProps {
    children: React.ReactNode;
    onClick: () => void;
}

function DefaultButton({ children, onClick }: DefaultButtonProps) {
    return (
        <button
            className="
                text-center
                bg-blue-600
                rounded-xl
                text-white
                py-2
                px-6
                hover:bg-blue-700
                transition
                cursor-pointer
            "
            onClick={onClick}
        >
            {children}
        </button>
    );
}

export default DefaultButton;