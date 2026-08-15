interface DefaultButtonProps {
    children: React.ReactNode;
    onClick: () => void;
}

function DefaultButton({ children, onClick }: DefaultButtonProps) {
    return (
        <button
            className="
                luxe-btn-primary
                text-sm
            "
            onClick={onClick}
        >
            {children}
        </button>
    );
}

export default DefaultButton;
