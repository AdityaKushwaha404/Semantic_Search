"""
Central configuration for feature flags.
"""
import os

"""
Central configuration for feature flags.

# `USE_LLM` controls whether any LLM execution runs. Read from environment
# so it can be toggled without editing source. Accepts common truthy values
# like 1/true/yes (case-insensitive).
"""

USE_LLM = os.getenv("USE_LLM", "false").strip().lower() in ("1", "true", "yes")

# Which LLM provider to use when `USE_LLM` is True. Options: 'openai' or 'gemini'.
# You can also set the environment variable `LLM_PROVIDER` to override this value.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")

# When using Gemini, set the following environment variables instead of
# storing keys here. Example (bash):
# export LLM_PROVIDER=gemini
# export GEMINI_API_URL="https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
# export GEMINI_API_KEY="<YOUR_API_KEY>"

