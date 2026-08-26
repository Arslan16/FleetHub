import {
    useCallback,
    useEffect,
    useRef,
} from "react";

import { Terminal as XTerm } from "xterm";
import { FitAddon } from "xterm-addon-fit";

import "xterm/css/xterm.css";
import { createTerminal } from "./Xterm";
import { createSocket } from "./Socket";

import { useServer } from "../../../../../context/ServerContext";

interface ConnectionProps {
    setSessionId: (arg0: string) => void
    host: string;
    port?: number;
    username: string;
    password?: string;

    rows?: number;
    cols?: number;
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
    const {server} = useServer()
    const terminalElementRef = useRef<HTMLDivElement | null>(null);
    const terminalContainerRef = useRef<HTMLDivElement | null>(null);
    const terminalRef = useRef<XTerm | null>(null);
    const fitAddonRef = useRef<FitAddon | null>(null);
    const socketRef = useRef<WebSocket | null>(null);
    const lastSizeRef = useRef({
        cols: 0,
        rows: 0,
    });

    const resizeTimeoutRef = useRef<number | null>(null);
    if (server == null) return;
    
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

        let terminal = createTerminal(cols, rows)

        const fitAddon = new FitAddon();

        terminal.loadAddon(fitAddon);
        terminal.open(element);

        terminalRef.current = terminal;
        fitAddonRef.current = fitAddon;

        function onOpen(){
            requestAnimationFrame(() => {
                fitAddon.fit();
                sendResize();
            });
        }

        createSocket(
            server.static.id,
            host,
            port,
            username,
            terminal,
            onOpen,
            setSessionId,
            password,
        ).then((socket) => {
            if (socket == null) {
                return
            }
            socketRef.current = socket;
            if (terminalContainerRef.current != null) {
                const observer = new ResizeObserver(() => {
                    requestAnimationFrame(() => {
                        fitAddon.fit();
                        sendResize();
                    });
                });
                observer.observe(terminalContainerRef.current);
            }
            const dataDisposable = terminal.onData((data) => {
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
        });
    }, [
        host,
        port,
        username,
        password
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
                        p-3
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
                            text-left
                        "
                    />
                </div>
            </div>
        </div>
    );
}

export default Connection;