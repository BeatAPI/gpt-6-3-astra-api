import OpenAI from "openai";
import type { ResponseInputItem, FunctionTool } from "openai/resources/responses/responses";

export const model = "gpt-6.3-astra";
export function client() {
  return new OpenAI({ apiKey: process.env.BEATAPI_API_KEY, baseURL: "https://api.beatapi.io/v1", maxRetries: 0, timeout: 90_000 });
}

export async function chat(api: OpenAI, prompt: string) {
  const response = await api.chat.completions.create({ model, messages: [{ role: "user", content: prompt }] });
  return response.choices[0]?.message.content;
}

export async function respond(api: OpenAI, prompt: string) {
  const tool: FunctionTool = { type: "function", name: "scene_fps", description: "Read scene FPS",
    parameters: { type: "object", properties: {}, required: [], additionalProperties: false }, strict: true };
  const input: ResponseInputItem[] = [{ role: "user", content: prompt }];
  const result = await api.responses.create({ model, input, tools: [tool], store: false,
    reasoning: { effort: "medium" }, include: ["reasoning.encrypted_content"],
    tool_choice: { type: "function", name: tool.name } });
  const calls = result.output.filter(item => item.type === "function_call");
  if (!calls.length) return result.output_text;
  for (const item of result.output) {
    if (item.type === "function_call" || item.type === "reasoning" || item.type === "message") input.push(item);
  }
  for (const call of calls) {
    if (call.name !== tool.name) throw new Error("Unexpected tool");
    input.push({ type: "function_call_output", call_id: call.call_id, output: "24" });
  }
  return (await api.responses.create({ model, input, tools: [tool], store: false })).output_text;
}

export interface RenderReview { fileId: string; soundtrack?: Buffer }
export async function review(api: OpenAI, { fileId, soundtrack }: RenderReview) {
  const content: Record<string, unknown>[] = [
    { type: "input_video_reference", execution: "server", file_id: fileId },
    { type: "input_text", text: "Review the lighting, camera motion and soundtrack. Cite timecodes." }
  ];
  if (soundtrack) content.push({ type: "input_audio", audio_url: "data:audio/wav;base64," + soundtrack.toString("base64") });
  return api.post("/responses", { body: { model, input: [{ role: "user", content }], tools: [{ type: "video_read", execution: "server" }] } });
}
