#!/usr/bin/env bash
set -euo pipefail
: "${BEATAPI_API_KEY:?Export your BeatAPI key first}"
api='https://api.beatapi.io/v1'
post() {
  curl --fail-with-body -sS --max-time 120 -H "Authorization: Bearer $BEATAPI_API_KEY" \
    -H 'Content-Type: application/json' --data-binary @- "$api/$1"
}
case "${1:-}" in
  responses) echo '{"model":"gpt-6.3-astra","input":"Describe a three-point lighting rig.","reasoning":{"effort":"medium"}}' | post responses ;;
  chat) echo '{"model":"gpt-6.3-astra","messages":[{"role":"user","content":"When should I use a fill light?"}]}' | post chat/completions ;;
  cache)
    : "${BRIEF_FILE:?Set BRIEF_FILE to a long, stable scene brief}"
    for question in 'Review the lighting.' 'Review the camera motion.'; do
      jq -n --rawfile brief "$BRIEF_FILE" --arg question "$question" '{model:"gpt-6.3-astra",prompt_cache_key:"shot-review",input:($brief+"\n"+$question)}' | post responses
    done ;;
  media)
    : "${VIDEO_FILE_ID:?Set a compatible hosted video file ID}"
    jq -n --arg id "$VIDEO_FILE_ID" '{model:"gpt-6.3-astra",tools:[{type:"video_read",execution:"server"}],input:[{role:"user",content:[{type:"input_video_reference",execution:"server",file_id:$id},{type:"input_text",text:"Review shot stability and soundtrack sync with timecodes."}]}]}' | post responses ;;
  *) echo 'Usage: bash curl/examples.sh responses|chat|cache|media' >&2; exit 2 ;;
esac
