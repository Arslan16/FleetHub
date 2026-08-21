interface DefaultButtonProps {
    children: React.ReactNode;
    onClick: () => void;
    disabled?: boolean;
}

function AccentButton({ children, onClick, disabled = false }: DefaultButtonProps) {
    return (
        <button
            type="button"
            className="luxe-btn-primary text-sm"
            onClick={onClick}
            disabled={disabled}
        >
            {children}
        </button>
    );
}

export default AccentButton;
