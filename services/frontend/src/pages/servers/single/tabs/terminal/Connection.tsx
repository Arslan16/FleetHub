import {
    useCallback,
    useEffect,
    useRef,
} from "react";

import { Terminal as XTerm } from "xterm";
import { FitAddon } from "xterm-addon-fit";

import "xterm/css/xterm.css";

interface ConnectionProps {
    setSessionId: (arg0: string) => void
    host: string;
    port?: number;
    username: string;
    password?: string;

    rows?: number;
    cols?: number;
}

interface TerminalMessage {
    type: "output" | "error" | "connected" | "closed";
    session_id?: string
    data?: string;
}

function Connection({
    setSessionId,
    host,
    port = 22,
    username,
    password,
    rows = 24,
    cols = 80,
}: ConnectionProps) {
    const terminalElementRef =
        useRef<HTMLDivElement | null>(null);

    const terminalContainerRef =
        useRef<HTMLDivElement | null>(null);

    const terminalRef =
        useRef<XTerm | null>(null);

    const fitAddonRef =
        useRef<FitAddon | null>(null);

    const socketRef =
        useRef<WebSocket | null>(null);

    const lastSizeRef = useRef({
        cols: 0,
        rows: 0,
    });

    const resizeTimeoutRef =
        useRef<number | null>(null);

    const sendResize = useCallback(() => {
        const terminal = terminalRef.current;
        const socket = socketRef.current;

        if (
            !terminal ||
            !socket ||
            socket.readyState !== WebSocket.OPEN
        ) {
            return;
        }

        const cols = terminal.cols;
        const rows = terminal.rows;

        if (
            lastSizeRef.current.cols === cols &&
            lastSizeRef.current.rows === rows
        ) {
            return;
        }

        lastSizeRef.current = {
            cols,
            rows,
        };

        socket.send(
            JSON.stringify({
                type: "resize",
                cols,
                rows,
            }),
        );
    }, []);

    useEffect(() => {
        const element =
            terminalElementRef.current;

        const container =
            terminalContainerRef.current;

        if (!element || !container) {
            return;
        }

        const terminal = new XTerm({
            cursorBlink: true,
            convertEol: true,

            cols,
            rows,

            fontFamily:
                '"JetBrains Mono", ui-monospace, monospace',

            fontSize: 13,

            lineHeight: 1.25,

            cursorStyle: "bar",

            theme: {
                background: "#0b0d12",
                foreground: "#d4d4d8",

                cursor: "#e3b567",
                cursorAccent: "#0b0d12",

                selectionBackground:
                    "rgba(227, 181, 103, 0.22)",

                black: "#07080b",
                red: "#f2596b",
                green: "#34d399",
                yellow: "#f0b429",
                blue: "#4fb8e8",
                magenta: "#c084fc",
                cyan: "#67e8f9",
                white: "#e4e4e7",

                brightBlack: "#52525b",
                brightRed: "#fb7185",
                brightGreen: "#6ee7b7",
                brightYellow: "#facc15",
                brightBlue: "#7dd3fc",
                brightMagenta: "#d8b4fe",
                brightCyan: "#a5f3fc",
                brightWhite: "#fafafa",
            },
        });

        const fitAddon = new FitAddon();

        terminal.loadAddon(fitAddon);
        terminal.open(element);

        terminalRef.current = terminal;
        fitAddonRef.current = fitAddon;

        const socket = new WebSocket(
            `${import.meta.env.VITE_SSH_SERVICE_URL}/connect`,
        );

        socketRef.current = socket;

        socket.addEventListener(
            "open",
            () => {
                socket.send(
                    JSON.stringify({
                        host,
                        port,
                        username,
                        password,
                    }),
                );

                requestAnimationFrame(() => {
                    fitAddon.fit();
                    sendResize();
                });
            },
        );

        socket.addEventListener(
            "message",
            (event) => {
                try {
                    const message =
                        JSON.parse(
                            event.data,
                        ) as TerminalMessage;

                    switch (message.type) {
                        case "output":
                            if (message.data) {
                                terminal.write(
                                    message.data,
                                );
                            }
                            break;

                        case "error":
                            if (message.data) {
                                terminal.write(
                                    `\r\n\x1b[31m${message.data}\x1b[0m\r\n`,
                                );
                            }
                            break;

                        case "connected":
                            if (message.session_id != null) setSessionId(message.session_id)
                            terminal.write(
                                "\x1b[90mConnected.\x1b[0m\r\n",
                            );
                            break;

                        case "closed":
                            terminal.write(
                                "\r\n\x1b[90mConnection closed.\x1b[0m\r\n",
                            );
                            break;
                    }
                } catch {
                    terminal.write(event.data);
                }
            },
        );

        socket.addEventListener(
            "close",
            () => {
                terminal.write(
                    "\r\n\x1b[90mConnection closed.\x1b[0m\r\n",
                );
            },
        );

        socket.addEventListener(
            "error",
            () => {
                terminal.write(
                    "\r\n\x1b[31mConnection error.\x1b[0m\r\n",
                );
            },
        );

        const dataDisposable =
            terminal.onData((data) => {
                if (
                    socket.readyState !==
                    WebSocket.OPEN
                ) {
                    return;
                }

                socket.send(
                    JSON.stringify({
                        type: "input",
                        data,
                    }),
                );
            });

        return () => {
            if (
                resizeTimeoutRef.current !==
                null
            ) {
                window.clearTimeout(
                    resizeTimeoutRef.current,
                );
            }

            // observer.disconnect();
            dataDisposable.dispose();

            socket.close();
            terminal.dispose();

            socketRef.current = null;
            terminalRef.current = null;
            fitAddonRef.current = null;
        };
    }, [
        host,
        port,
        username,
        password,
        cols,
        rows
    ]);

    return (
        <div className="luxe-animate-in flex h-full min-h-0 w-full min-w-0">
            <div className="luxe-panel flex h-full min-h-0 w-full min-w-0 flex-col overflow-hidden">
                {/* Header */}
                <div className="flex shrink-0 items-center justify-between border-b border-white/5 px-4 py-3">
                    <div className="flex min-w-0 items-center gap-3">
                        <span className="luxe-badge luxe-badge-online">
                            <span className="luxe-badge-dot" />
                            SSH
                        </span>

                        <div className="flex min-w-0 items-center">
                            <span className="font-mono-luxe shrink-0 text-sm text-zinc-200">
                                {username}
                            </span>

                            <span className="text-zinc-600">
                                @
                            </span>

                            <span className="font-mono-luxe min-w-0 truncate text-sm text-zinc-400">
                                {host}
                            </span>

                            <span className="text-zinc-600">
                                :
                            </span>

                            <span className="font-mono-luxe shrink-0 text-sm text-zinc-500">
                                {port}
                            </span>
                        </div>
                    </div>

                    <span className="luxe-kicker shrink-0">
                        TERMINAL
                    </span>
                </div>

                {/* Terminal viewport */}
                <div
                    ref={terminalContainerRef}
                    className="
                        min-h-0
                        min-w-0
                        flex-1
                        overflow-auto
                        bg-[#0b0d12]
                    "
                >
                    <div
                        ref={terminalElementRef}
                        className="
                            h-full
                            min-h-0
                            min-w-0
                            w-full
                            overflow-hidden
                            p-3
                            text-left
                        "
                    />
                </div>
            </div>
        </div>
    );
}

export default Connection;