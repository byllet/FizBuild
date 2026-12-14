from pathlib import Path
from typing import ClassVar

from pydantic import BaseModel, Field
from yaml import safe_load


class ServiceAddress(BaseModel):
    host: ClassVar[str] = "127.0.0.1"
    port: int = Field(ge=1, le=65535)

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"


class Config(BaseModel):
    gateway: ServiceAddress
    fss: ServiceAddress
    fas: ServiceAddress


config_path = Path(__file__).with_name("config.yaml")
settings = Config.model_validate(safe_load(config_path.read_text(encoding="utf-8")))
