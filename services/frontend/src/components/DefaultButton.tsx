
interface DefaultButtonProps {
    children: React.ReactNode;
    onClick: () => void;
    disabled?: boolean
}

function DefaultButton({ children, onClick, disabled = false }: DefaultButtonProps) {
    return (
        <button
            type="button"
            className="luxe-btn-ghost !rounded-lg !px-3 !py-1.5 text-sm"
            onClick={onClick}
            disabled={disabled}
        >
            {children}
        </button>
    );
}

export default DefaultButton;
