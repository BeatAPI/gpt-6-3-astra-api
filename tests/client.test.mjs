import assert from "node:assert/strict";
import test from "node:test";
import OpenAI from "openai";
import { chat, respond, review } from "../dist/client.js";

function mock(replies) {
  const requests = [];
  const api = new OpenAI({ apiKey: "offline-fixture", baseURL: "https://unit.invalid/v1", maxRetries: 0,
    fetch: async (url, options) => {
      requests.push({ path: new URL(url).pathname, body: JSON.parse(options.body) });
      return Response.json(replies.shift());
    } });
  return { api, requests };
}
test("Chat uses its own route", async () => {
  const {api,requests} = mock([{ choices: [{ message: { content: "rim" } }] }]);
  assert.equal(await chat(api,"lighting"),"rim");
  assert.equal(requests[0].path,"/v1/chat/completions");
  assert.equal(requests[0].body.model,"gpt-6.3-astra");
});
test("Return tool results with their original call ID", async () => {
  const {api,requests} = mock([{object:"response",output:[{type:"function_call",name:"scene_fps",call_id:"c1",arguments:"{}"}]},
    {object:"response",output:[{type:"message",content:[{type:"output_text",text:"24 fps"}]}]}]);
  assert.equal(await respond(api,"What frame rate?"),"24 fps");
  assert.deepEqual(requests[1].body.input.at(-1),{type:"function_call_output",call_id:"c1",output:"24"});
});
test("Native video reference and audio input use Responses", async () => {
  const {api,requests} = mock([{output:[]}]);
  await review(api,{fileId:"fixture",soundtrack:Buffer.from([1,2])});
  assert.equal(requests[0].path,"/v1/responses");
  assert.equal(requests[0].body.input[0].content.at(-1).audio_url,"data:audio/wav;base64,AQI=");
});
