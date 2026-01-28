"""Provider fixtures for testing."""

from src.models.provider import Provider, ProviderStatus, ProviderType


def create_test_provider(
    name: str = "test-openai",
    provider_type: str = ProviderType.OPENAI.value,
    status: str = ProviderStatus.HEALTHY.value,
) -> Provider:
    """Create a test provider."""
    return Provider(
        name=name,
        type=provider_type,
        status=status,
        enabled=True,
        cost_per_1k_tokens_input=0.0015,
        cost_per_1k_tokens_output=0.002,
        supports_streaming=True,
        supports_embeddings=True,
    )
