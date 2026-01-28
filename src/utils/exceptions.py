"""Custom exceptions for the application."""


class GenOrchestratorException(Exception):
    """Base exception for all GenOrchestrator errors."""

    pass


class ProviderError(GenOrchestratorException):
    """Error related to provider operations."""

    pass


class ProviderNotFoundError(ProviderError):
    """Provider not found."""

    pass


class ProviderUnavailableError(ProviderError):
    """Provider is currently unavailable."""

    pass


class AuthenticationError(GenOrchestratorException):
    """Authentication related error."""

    pass


class RateLimitError(GenOrchestratorException):
    """Rate limit exceeded."""

    pass


class BudgetExceededError(GenOrchestratorException):
    """Budget limit exceeded."""

    pass


class ConfigurationError(GenOrchestratorException):
    """Configuration related error."""

    pass


class ABTestError(GenOrchestratorException):
    """A/B test related error."""

    pass
