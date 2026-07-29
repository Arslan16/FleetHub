import {
    createContext,
    useContext,
    useRef,
    useState,
    type ReactNode
} from "react";

import * as Dialog from "@radix-ui/react-dialog";

export interface DialogOptions {
    title: string;
    description: string;
    confirmText?: string;
    cancelText?: string;
}

interface DialogContextType {
    showDialog: (options: DialogOptions) => Promise<boolean>;
}

const DialogContext = createContext<DialogContextType | null>(null);

export function DialogProvider({ children }: { children: ReactNode }) {

    const [dialog, setDialog] = useState<DialogOptions | null>(null);

    const resolver = useRef<(value: boolean) => void | null>(null);

    async function showDialog(
        options: DialogOptions
    ): Promise<boolean> {

        setDialog(options);

        return new Promise<boolean>((resolve) => {
            resolver.current = resolve;
        });
    }

    function onConfirm() {
        resolver.current?.(true);
        resolver.current = null;
        setDialog(null);
    }

    function onCancel() {
        resolver.current?.(false);
        resolver.current = null;
        setDialog(null);
    }

    return (
        <DialogContext.Provider
            value={{
                showDialog
            }}
        >
            {children}

            <Dialog.Root
                open={dialog !== null}
                onOpenChange={(open) => {
                    if (!open) {
                        onCancel();
                    }
                }}
            >
                <Dialog.Portal>

                    <Dialog.Overlay
                        className="fixed inset-0 bg-black/50"
                    />

                    <Dialog.Content
                        className="
                            fixed
                            left-1/2
                            top-1/2
                            -translate-x-1/2
                            -translate-y-1/2
                            rounded-xl
                            bg-white
                            p-6
                            shadow-xl
                            w-[400px]
                        "
                    >

                        <Dialog.Title className="text-xl font-bold">
                            {dialog?.title}
                        </Dialog.Title>

                        <Dialog.Description className="mt-3">
                            {dialog?.description}
                        </Dialog.Description>

                        <div className="flex justify-end gap-3 mt-6">

                            <button
                                className="border rounded-xl px-4 py-2 cursor-pointer"
                                onClick={onCancel}
                            >
                                {dialog?.cancelText ?? "Отмена"}
                            </button>

                            <button
                                className="bg-red-500 text-white rounded-xl px-4 py-2 cursor-pointer"
                                onClick={onConfirm}
                            >
                                {dialog?.confirmText ?? "ОК"}
                            </button>

                        </div>

                    </Dialog.Content>

                </Dialog.Portal>

            </Dialog.Root>

        </DialogContext.Provider>
    );
}

export function useDialog() {

    const context = useContext(DialogContext);

    if (!context) {
        throw new Error(
            "useDialog must be used inside DialogProvider"
        );
    }

    return context;
}