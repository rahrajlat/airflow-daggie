import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { resolve } from "path";

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: "dist",
    emptyOutDir: true,
    lib: {
      entry: resolve(__dirname, "src/plugin-entry.tsx"),
      name: "DagaachuBundle",
      fileName: () => "daggie.js",
      formats: ["iife"], // single browser JS file
    },
    rollupOptions: {
      external: ["react"], // use Airflow's React
      output: {
        globals: {
          react: "React",
        },
      },
    },
  },
  define: {
    "process.env.NODE_ENV": JSON.stringify("production"), // ✅ ok
    // ❌ remove the bad one: "process.env": "({})"
    // If we still see `process` errors, we'll handle it via a runtime shim.
  },
});
