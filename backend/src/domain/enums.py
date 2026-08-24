from enum import Enum


class IntentType(str, Enum):
    REPORT_GENERATION = "report_generation"
    DATA_QUERY = "data_query"
    CHAT = "chat"
    UNKNOWN = "unknown"


class AgentStage(str, Enum):
    INTENT_RECOGNITION = "intent_recognition"
    DATA_COLLECTION = "data_collection"
    DATA_ANALYSIS = "data_analysis"
    DATA_CONFIRMATION = "data_confirmation"
    REPORT_GENERATION = "report_generation"
    REPORT_PREVIEW = "report_preview"
    CHANNEL_FORWARD = "channel_forward"
    COMPLETED = "completed"
    FAILED = "failed"


class ChannelType(str, Enum):
    FEISHU = "feishu"
    DINGTALK = "dingtalk"
    EMAIL = "email"


class FileType(str, Enum):
    CSV = "csv"
    EXCEL = "excel"
    PPTX = "pptx"
    PDF = "pdf"
    IMAGE = "image"
    OTHER = "other"


class SessionStatus(str, Enum):
    ACTIVE = "active"
    WAITING_INTERRUPT = "waiting_interrupt"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"


class ReportStatus(str, Enum):
    GENERATED = "generated"
    CONFIRMED = "confirmed"
    FORWARDED = "forwarded"
    FAILED = "failed"
