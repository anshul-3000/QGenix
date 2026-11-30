import os

# Force deterministic tests: never call the network for LLM features.
os.environ['ENABLE_AI_GENERATION'] = 'false'
os.environ['ENABLE_AI_QUALITY_REVIEW'] = 'false'
