import { defineConfig } from "@hey-api/openapi-ts";

export default defineConfig({
  input: "http://127.0.0.1:8000/openapi.json", // sign up at app.heyapi.dev
  output: "src/client",
  plugins: [
    // ...other plugins
    "@hey-api/typescript",
    {
      name: "@hey-api/sdk",
      operations: {
        containerName: "FooSdk",
        strategy: "single",
      },
    },
    "@hey-api/sdk",
  ],
});
