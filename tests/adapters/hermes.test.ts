import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

describe("Hermes plugin", () => {
  it("coexists with RTK while preserving Context Mode routing", () => {
    const probe = resolve("tests/adapters/hermes_probe.py");
    const plugin = resolve(".hermes-plugin/__init__.py");
    const raw = execFileSync("python3", [probe, plugin], { encoding: "utf8" });
    const result = JSON.parse(raw);

    expect(result.hooks).toEqual(["pre_llm_call", "pre_tool_call"]);
    expect(result.build_action).toBe("block");
    expect(result.http_action).toBe("block");
    expect(result.safe_passthrough).toBe(true);
    expect(result.guidance_has_rtk_proxy).toBe(true);
    expect(result.guidance_once).toBe(true);
  });
});
