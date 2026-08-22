import {
    createContext,
    useContext,
    useRef,
    useState,
    type ReactNode,
} from "react";

import * as Dialog from "@radix-ui/react-dialog";

export interface DialogOptions {
    title: string;
    description: string;
    confirmText?: string;
    cancelText?: string;
}

export interface InputDialogOptions {
    title: string;
    description: string;
    placeholder?: string;
    defaultValue?: string;
    confirmText?: string;
    cancelText?: string;
}

interface DialogContextType {
    showDialog: (
        options: DialogOptions,
    ) => Promise<boolean>;

    showInputDialog: (
        options: InputDialogOptions,
    ) => Promise<string | null>;
}

const DialogContext =
    createContext<DialogContextType | null>(null);

export function DialogProvider({
    children,
}: {
    children: ReactNode;
}) {
    const [dialog, setDialog] =
        useState<DialogOptions | null>(null);

    const [inputDialog, setInputDialog] =
        useState<InputDialogOptions | null>(null);

    const [inputValue, setInputValue] =
        useState("");

    const resolver =
        useRef<(value: boolean) => void | null>(null);

    const inputResolver =
        useRef<(value: string | null) => void | null>(null);

    async function showDialog(
        options: DialogOptions,
    ): Promise<boolean> {
        setDialog(options);

        return new Promise<boolean>((resolve) => {
            resolver.current = resolve;
        });
    }

    async function showInputDialog(
        options: InputDialogOptions,
    ): Promise<string | null> {
        setInputValue(options.defaultValue ?? "");
        setInputDialog(options);

        return new Promise<string | null>((resolve) => {
            inputResolver.current = resolve;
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

    function onInputConfirm() {
        inputResolver.current?.(inputValue);
        inputResolver.current = null;
        setInputDialog(null);
        setInputValue("");
    }

    function onInputCancel() {
        inputResolver.current?.(null);
        inputResolver.current = null;
        setInputDialog(null);
        setInputValue("");
    }

    return (
        <DialogContext.Provider
            value={{
                showDialog,
                showInputDialog,
            }}
        >
            {children}

            {/* Обычный confirm dialog */}

            <Dialog.Root
                open={dialog !== null}
                onOpenChange={(open) => {
                    if (!open) {
                        onCancel();
                    }
                }}
            >
                <Dialog.Portal>
                    <Dialog.Overlay className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm" />

                    <Dialog.Content
                        className="
                            luxe-panel panel-glow luxe-animate-in
                            fixed z-[51]
                            left-1/2 top-1/2
                            -translate-x-1/2
                            -translate-y-1/2
                            rounded-2xl
                            p-7
                            w-[400px]
                            text-zinc-100
                        "
                    >
                        <Dialog.Title className="font-display text-lg font-bold text-zinc-100">
                            {dialog?.title}
                        </Dialog.Title>

                        <Dialog.Description className="mt-3 text-sm text-zinc-400">
                            {dialog?.description}
                        </Dialog.Description>

                        <div className="flex justify-end gap-3 mt-7">
                            <button
                                className="luxe-btn-ghost text-sm"
                                onClick={onCancel}
                            >
                                {dialog?.cancelText ?? "Отмена"}
                            </button>

                            <button
                                className="
                                    rounded-xl px-4 py-2 text-sm font-semibold cursor-pointer
                                    text-white bg-gradient-to-b from-[#f2596b] to-[#c62a3d]
                                    shadow-[0_10px_25px_-10px_rgba(242,89,107,0.6)]
                                    hover:brightness-110 transition
                                "
                                onClick={onConfirm}
                            >
                                {dialog?.confirmText ?? "ОК"}
                            </button>
                        </div>
                    </Dialog.Content>
                </Dialog.Portal>
            </Dialog.Root>

            {/* Input dialog */}

            <Dialog.Root
                open={inputDialog !== null}
                onOpenChange={(open) => {
                    if (!open) {
                        onInputCancel();
                    }
                }}
            >
                <Dialog.Portal>
                    <Dialog.Overlay className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm" />

                    <Dialog.Content
                        className="
                            luxe-panel panel-glow luxe-animate-in
                            fixed z-[51]
                            left-1/2 top-1/2
                            -translate-x-1/2
                            -translate-y-1/2
                            rounded-2xl
                            p-7
                            w-[400px]
                            text-zinc-100
                        "
                    >
                        <Dialog.Title className="font-display text-lg font-bold text-zinc-100">
                            {inputDialog?.title}
                        </Dialog.Title>

                        <Dialog.Description className="mt-3 text-sm text-zinc-400">
                            {inputDialog?.description}
                        </Dialog.Description>

                        <input
                            autoFocus
                            value={inputValue}
                            onChange={(event) =>
                                setInputValue(event.target.value)
                            }
                            onKeyDown={(event) => {
                                if (event.key === "Enter") {
                                    onInputConfirm();
                                }
                            }}
                            placeholder={inputDialog?.placeholder}
                            className="
                                mt-5 w-full rounded-xl
                                border border-white/10
                                bg-white/[0.03]
                                px-3 py-2.5
                                text-sm text-zinc-200
                                outline-none
                                transition
                                focus:border-[rgba(227,181,103,0.4)]
                            "
                        />

                        <div className="flex justify-end gap-3 mt-7">
                            <button
                                className="luxe-btn-ghost text-sm"
                                onClick={onInputCancel}
                            >
                                {inputDialog?.cancelText ?? "Отмена"}
                            </button>

                            <button
                                className="
                                    rounded-xl px-4 py-2 text-sm font-semibold cursor-pointer
                                    text-white bg-gradient-to-b from-[#f2596b] to-[#c62a3d]
                                    shadow-[0_10px_25px_-10px_rgba(242,89,107,0.6)]
                                    hover:brightness-110 transition
                                "
                                onClick={onInputConfirm}
                            >
                                {inputDialog?.confirmText ?? "Создать"}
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
            "useDialog must be used inside DialogProvider",
        );
    }

    return context;
}