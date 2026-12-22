import { defineConfig } from "@hey-api/openapi-ts";

export default defineConfig({
	input: "http://127.0.0.1:8000/openapi.json", // sign up at app.heyapi.dev
	output: "src/client",
	plugins: [
		{ name: "@hey-api/client-fetch", baseUrl: "/api" },
		// ...other plugins
		"@hey-api/typescript",
		{
			name: "@hey-api/sdk",
			operations: {
				strategy: "byTags",
      			containerName: "{{name}}Service",
			},
		},
		"@hey-api/sdk",
		'@tanstack/react-query'
	],
});
