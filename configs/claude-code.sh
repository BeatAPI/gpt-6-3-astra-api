# From a local build of the sibling gpt-6-3-astra-mcp repository.
# Export BEATAPI_API_KEY before starting Claude. The child inherits the environment.
claude mcp add --transport stdio beatapi-astra -- node "$PWD/dist/index.js"
claude mcp get beatapi-astra
# Ask Claude to use gpt_6_3_astra_respond. Claude's host model is configured separately.
