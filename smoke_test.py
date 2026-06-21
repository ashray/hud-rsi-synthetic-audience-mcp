"""Smoke test the MCP server helper functions without starting MCP stdio."""

import os

from server import _provider_choice, synthetic_audience_feedback


def main() -> None:
    previous_provider = os.environ.get("SYNTH_AUDIENCE_PROVIDER")
    previous_model = os.environ.get("SYNTH_AUDIENCE_MODEL")
    previous_tuned_model = os.environ.get("SYNTH_AUDIENCE_TUNED_MODEL")
    previous_openai_key = os.environ.get("OPENAI_API_KEY")
    previous_anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    previous_fireworks_key = os.environ.get("FIREWORKS_API_KEY")
    try:
        os.environ.pop("OPENAI_API_KEY", None)
        os.environ.pop("ANTHROPIC_API_KEY", None)
        os.environ.pop("FIREWORKS_API_KEY", None)
        os.environ.pop("SYNTH_AUDIENCE_PROVIDER", None)
        assert _provider_choice("auto") is None

        os.environ["SYNTH_AUDIENCE_TUNED_MODEL"] = "accounts/example/models/tuned"
        assert _provider_choice("tuned") == ("fireworks", "accounts/example/models/tuned")
    finally:
        if previous_provider is None:
            os.environ.pop("SYNTH_AUDIENCE_PROVIDER", None)
        else:
            os.environ["SYNTH_AUDIENCE_PROVIDER"] = previous_provider
        if previous_model is None:
            os.environ.pop("SYNTH_AUDIENCE_MODEL", None)
        else:
            os.environ["SYNTH_AUDIENCE_MODEL"] = previous_model
        if previous_openai_key is None:
            os.environ.pop("OPENAI_API_KEY", None)
        else:
            os.environ["OPENAI_API_KEY"] = previous_openai_key
        if previous_anthropic_key is None:
            os.environ.pop("ANTHROPIC_API_KEY", None)
        else:
            os.environ["ANTHROPIC_API_KEY"] = previous_anthropic_key
        if previous_fireworks_key is None:
            os.environ.pop("FIREWORKS_API_KEY", None)
        else:
            os.environ["FIREWORKS_API_KEY"] = previous_fireworks_key
        if previous_tuned_model is None:
            os.environ.pop("SYNTH_AUDIENCE_TUNED_MODEL", None)
        else:
            os.environ["SYNTH_AUDIENCE_TUNED_MODEL"] = previous_tuned_model

    asset = "We are launching an MCP tool that predicts whether a blog post will resonate with startup founders before publishing."
    audience = "Technical startup founders who write online and care about fast feedback from credible early readers."
    feedback = synthetic_audience_feedback(asset, audience, backend="unsupported")
    assert "Unsupported backend" in feedback
    print("synthetic_audience_mcp_smoke=passed")


if __name__ == "__main__":
    main()
