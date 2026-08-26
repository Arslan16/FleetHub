import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'


export default defineConfig({
    plugins: [react(), tailwindcss()],
    server: {
      host: "0.0.0.0",
      allowedHosts: ["fleethub.docker", "fleethub.k8s", "frontend"],
      hmr: {
      protocol: "wss",
      host: "fleethub.docker",
      clientPort: 443,
      },
    },
})
