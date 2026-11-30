# Creator Hub v3.0 — Local AI Bridge

Owner-invoked local Ollama inventory probe and offline prompt builder.

## Capabilities
- Strict HTTP loopback allowlist: 127.0.0.1, localhost, ::1.
- Reads only GET /api/tags; never loads a model or sends a prompt.
- Builds editorial prompts offline for manual copy/paste.
- No cloud provider, API key, telemetry, publishing, upload, or manuscript write.

## Termux

    python scripts/local_ai_bridge.py inventory
    python scripts/local_ai_bridge.py inventory --url http://127.0.0.1:11434
    python scripts/local_ai_bridge.py prompt --title MY_EBOOK --task REVIEW_OUTLINE
    python test/test_local_ai_bridge.py

If Ollama is unavailable, inventory reports an error without remote fallback. The prompt command does not communicate with any model. This is not yet a GGUF runtime or inference interface.
