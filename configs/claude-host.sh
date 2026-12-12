# For Astra as the host model, run a loopback Messages-to-Responses bridge.
# Install litellm[proxy] in an isolated environment and set BEATAPI_API_KEY.
# Set ASTRA_LOCAL_PROXY_KEY privately in both terminal sessions.
# Terminal 1:
litellm --config configs/claude-gateway.yaml --host 127.0.0.1 --port 4000
# Terminal 2:
env -u ANTHROPIC_API_KEY ANTHROPIC_BASE_URL=http://127.0.0.1:4000 ANTHROPIC_AUTH_TOKEN="$ASTRA_LOCAL_PROXY_KEY" ANTHROPIC_DEFAULT_HAIKU_MODEL=gpt-6.3-astra claude --model gpt-6.3-astra
