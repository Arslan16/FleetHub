import { Terminal as XTerm } from "xterm";


export function createTerminal(cols: number, rows: number) {
    return new XTerm({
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
}