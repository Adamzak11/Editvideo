/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);

// Cloud container: Remotion can't download its own Chrome here, so reuse the
// preinstalled headless shell when present. On your own machine this is skipped.
import fs from "node:fs";
const localShell = "/opt/pw-browsers/chromium_headless_shell";
if (fs.existsSync(localShell)) {
  Config.setBrowserExecutable(localShell);
}
