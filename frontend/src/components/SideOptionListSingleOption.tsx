interface SideOptionProps {
    children: React.ReactNode;
    onClick: () => void;
}

export function SideOption({ children, onClick }: SideOptionProps) {
    return (
        <div
            onClick={ onClick }
            className="
                px-5
                py-3
                rounded-xl
                text-gray-700
                hover:bg-blue-500
                hover:text-white
                cursor-pointer
                transition
            "
        >
            {children}
        </div>
    )
}