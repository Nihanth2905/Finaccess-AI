from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

LanguageCode = Literal["en", "hi", "kn", "te"]
RiskLevel = Literal["low", "caution", "high"]
NameConsistency = Literal["match", "mismatch", "not_enough_data"]


class GuideTurn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    answer: str = Field(min_length=1, max_length=6000)


class GuideRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    language: LanguageCode = "en"
    history: list[GuideTurn] = Field(default_factory=list, max_length=8)


class GuideResponse(BaseModel):
    answer: str
    language: LanguageCode
    sources: list[str]
    disclaimer: str


class DocumentOCRResult(BaseModel):
    document: str
    text_detected: bool
    name_detected: bool
    character_count: int = Field(ge=0)


class DocumentCheckResponse(BaseModel):
    documents: list[DocumentOCRResult]
    name_consistency: NameConsistency
    names_compared: int = Field(ge=0)
    detail: str
    disclaimer: str


class MonthlyStatementSummary(BaseModel):
    month: str
    money_in: float = Field(ge=0)
    money_out: float = Field(ge=0)
    transactions: int = Field(ge=0)


class BankStatementResult(BaseModel):
    document: str
    bank_name: str | None
    period_start: str | None
    period_end: str | None
    text_detected: bool
    transactions_found: int = Field(ge=0)
    transactions_parsed: int = Field(ge=0)
    monthly_summary: list[MonthlyStatementSummary]


class StatementComparisonResponse(BaseModel):
    statements: list[BankStatementResult]
    disclaimer: str


BoundedInput = Annotated[str, Field(min_length=1, max_length=4000)]


class ProtectRequest(BaseModel):
    message: str = Field(default="", max_length=10000)
    urls: list[BoundedInput] = Field(default_factory=list, max_length=20)
    qr_contents: list[BoundedInput] = Field(default_factory=list, max_length=20)
    language: LanguageCode = "en"

    @field_validator("urls")
    @classmethod
    def validate_urls(cls, values: list[str]) -> list[str]:
        if any(len(value) > 2048 for value in values):
            raise ValueError("Each URL must be at most 2048 characters.")
        return values

    @model_validator(mode="after")
    def require_input(self) -> "ProtectRequest":
        if not (self.message.strip() or self.urls or self.qr_contents):
            raise ValueError("Provide a message, URL, or QR content to analyze.")
        return self


class ProtectResponse(BaseModel):
    risk_level: RiskLevel
    signal_codes: list[str] = Field(default_factory=list)
    signals: list[str]
    next_steps: list[str]
    disclaimer: str
