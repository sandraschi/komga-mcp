import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
export default defineConfig({
	plugins: [react()],
	server: {
		port: 11188,
		host: true,
		proxy: {
			"/api": "http://127.0.0.1:11187",
			"/mcp": "http://127.0.0.1:11187",
		},
	},
});
