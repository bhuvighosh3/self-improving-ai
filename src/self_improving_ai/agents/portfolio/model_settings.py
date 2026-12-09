"""Resolve Portfolio credentials without changing the team's runtime settings."""
import os
from dataclasses import dataclass, field
from functools import cached_property

from google.adk.models.google_llm import Gemini
from google import genai
from google.genai import types
from pydantic import Field, SecretStr

from self_improving_ai.config import settings

VERTEX_PROJECT_MISSING = "Set GOOGLE_CLOUD_PROJECT for the managed Gemini connection."


def portfolio_api_key() -> str:
    # An explicit empty local override disables A even if the team has a key.
    if "SIA_PORTFOLIO_API_KEY" in os.environ:
        return os.environ["SIA_PORTFOLIO_API_KEY"].strip()
    return (os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY") or "").strip()


@dataclass(frozen=True)
class PortfolioConnection:
    managed: bool = False
    api_key: SecretStr = field(default_factory=lambda: SecretStr(""), repr=False)
    project: str = ""
    location: str = "global"

    @property
    def configured(self) -> bool:
        return bool(self.project if self.managed else self.api_key.get_secret_value())

    @property
    def retry_identity(self) -> str:
        if self.managed:
            return f"vertex:{self.project}:{self.location}"
        return self.api_key.get_secret_value()

    def client(self, http_options: types.HttpOptions) -> genai.Client:
        if self.managed:
            return genai.Client(vertexai=True, project=self.project, location=self.location,
                                http_options=http_options)
        return genai.Client(vertexai=False, api_key=self.api_key.get_secret_value(),
                            http_options=http_options)


def portfolio_connection(api_key: str | None = None) -> PortfolioConnection:
    mode = settings.portfolio_auth_mode
    if mode != "vertex":
        key = portfolio_api_key() if api_key is None else api_key.strip()
        vertex_flag = os.getenv("GOOGLE_GENAI_USE_ENTERPRISE", os.getenv("GOOGLE_GENAI_USE_VERTEXAI", ""))
        if mode == "developer_api" or key or vertex_flag.lower() not in {"true", "1"}:
            return PortfolioConnection(api_key=SecretStr(key))
    return PortfolioConnection(managed=True, project=os.getenv("GOOGLE_CLOUD_PROJECT", "").strip(),
                               location=os.getenv("GOOGLE_CLOUD_LOCATION", "").strip() or "global")


class PortfolioGemini(Gemini):
    connection: PortfolioConnection = Field(exclude=True, repr=False)

    @cached_property
    def api_client(self) -> genai.Client:
        return self.connection.client(types.HttpOptions(timeout=60000, retry_options=self.retry_options))
