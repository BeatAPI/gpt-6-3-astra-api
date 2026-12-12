import { readFile } from "node:fs/promises";
import { chat, client, respond, review } from "../dist/client.js";
const [mode, value, wav] = process.argv.slice(2);
if (!["chat", "respond", "review"].includes(mode) || !value) {
  throw new Error("Use chat|respond PROMPT, or review FILE_ID [SOUNDTRACK.wav]");
}
const api = client();
if (mode === "review") console.log(await review(api, { fileId: value, soundtrack: wav && await readFile(wav) }));
else console.log(await ({ chat, respond }[mode])(api, value));
