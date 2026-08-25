import { Terminal } from "xterm";


interface TerminalMessage {
    type: "output" | "error" | "connected" | "closed";
    session_id?: string;
    data?: string;
}

interface SSHCredentials {
    id: number,
    host: string;
    port: number;
    username: string;
    password?: string;
}

function pemToArrayBuffer(pem: string): ArrayBuffer {
    const base64 = pem
        .replace("-----BEGIN PUBLIC KEY-----", "")
        .replace("-----END PUBLIC KEY-----", "")
        .replace(/\s/g, "");

    const binary = window.atob(base64);
    const bytes = new Uint8Array(binary.length);

    for (let index = 0; index < binary.length; index++) {
        bytes[index] = binary.charCodeAt(index);
    }

    return bytes.buffer;
}

async function getPublicKey(): Promise<CryptoKey> {
    const response = await fetch(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/public-key`,
        {
            credentials: "include",
        },
    );

    if (!response.ok) {
        throw new Error(
            `Failed to get public key: ${response.status}`,
        );
    }

    const data = await response.json();

    return crypto.subtle.importKey(
        "spki",
        pemToArrayBuffer(data.key),
        {
            name: "RSA-OAEP",
            hash: "SHA-256",
        },
        false,
        ["encrypt"],
    );
}

async function encryptCredentials(
    credentials: SSHCredentials,
): Promise<string> {
    const publicKey = await getPublicKey();

    const data = new TextEncoder().encode(
        JSON.stringify(credentials),
    );

    const encrypted = await crypto.subtle.encrypt(
        {
            name: "RSA-OAEP",
        },
        publicKey,
        data,
    );

    const bytes = new Uint8Array(encrypted);

    let binary = "";

    for (const byte of bytes) {
        binary += String.fromCharCode(byte);
    }

    return window.btoa(binary);
}

export async function createSocket(
    server_id: number,
    host: string,
    port: number,
    username: string,
    terminal: Terminal,
    onOpen: () => void,
    setSessionId: (id: string) => void,
    password?: string,
): Promise<WebSocket | null> {

    const credentials = await encryptCredentials({
        id: server_id,
        host: host,
        port: port,
        username: username,
        password: password,
    });

    const socket = new WebSocket(
        `${import.meta.env.VITE_SSH_SERVICE_URL}/connect`,
    );

    socket.addEventListener("open", () => {
        socket.send(
            JSON.stringify({
                credentials: credentials,
            }),
        );

        onOpen();
    });

    socket.addEventListener("message", (event) => {
        try {
            const message = JSON.parse(event.data) as TerminalMessage;

            switch (message.type) {
                case "output":
                    if (message.data) {
                        terminal.write(message.data);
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
                    if (message.session_id) {
                        setSessionId(message.session_id);
                    }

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
    });

    socket.addEventListener("close", () => {
        terminal.write(
            "\r\n\x1b[90mConnection closed.\x1b[0m\r\n",
        );
    });

    socket.addEventListener("error", () => {
        terminal.write(
            "\r\n\x1b[31mConnection error.\x1b[0m\r\n",
        );
    });

    return socket;
}
