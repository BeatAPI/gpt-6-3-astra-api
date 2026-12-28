# beatapi-gpt-6-3-astra

Python client for the [GPT 6.3 Astra API](https://beatapi.io/gpt-6-3-astra-api) on BeatAPI. Call text and Responses API endpoints from Python with one `BEATAPI_API_KEY`.

Review message schemas and request options in the [GPT Responses API Documentation](https://beatapi.io/docs/api-reference/text-api/gpt-responses) and check pay-as-you-go token rates on [BeatAPI Pricing](https://beatapi.io/pricing).

## Installation

```bash
python -m pip install beatapi-gpt-6-3-astra
export BEATAPI_API_KEY="your-api-key"
```

## Python

```python
from beatapi_gpt_6_3_astra import chat, respond

print(chat("Suggest a lighting setup for a studio portrait."))
print(respond("Draft a three-shot scene.")["output"])
```

## CLI

```bash
beatapi-gpt-6-3-astra chat "Suggest a lighting setup for a studio portrait."
beatapi-gpt-6-3-astra respond "Draft a three-shot scene."
```

## Pricing snapshot

Per million tokens (input, cached input, cache write, output): $2.00, $0.10, $2.50, $10.00 up to 272,000 input tokens; $4.00, $0.20, $5.00, $15.00 above that threshold.

## Resources

- **Model Page**: [GPT 6.3 Astra API](https://beatapi.io/gpt-6-3-astra-api)
- **Pricing**: [BeatAPI Pricing](https://beatapi.io/pricing)
- **API Reference**: [GPT Responses API Documentation](https://beatapi.io/docs/api-reference/text-api/gpt-responses)
- **Repository**: [BeatAPI/gpt-6-3-astra-api on GitHub](https://github.com/BeatAPI/gpt-6-3-astra-api)
- **Issues**: [BeatAPI/gpt-6-3-astra-api issues](https://github.com/BeatAPI/gpt-6-3-astra-api/issues)
