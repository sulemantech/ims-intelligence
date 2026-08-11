import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    manager = "manager"
    viewer = "viewer"


class EmploymentType(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    contractor = "contractor"


class ProjectStatus(str, enum.Enum):
    planned = "planned"
    active = "active"
    on_hold = "on_hold"
    completed = "completed"
    cancelled = "cancelled"


class ProjectType(str, enum.Enum):
    construction = "construction"
    maintenance = "maintenance"
    fit_out = "fit_out"
    infrastructure = "infrastructure"


class TrainingStatus(str, enum.Enum):
    valid = "valid"
    expiring_soon = "expiring_soon"
    expired = "expired"


class RiskRating(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class RiskStatus(str, enum.Enum):
    open = "open"
    monitored = "monitored"
    closed = "closed"


class IncidentSeverity(str, enum.Enum):
    minor = "minor"
    moderate = "moderate"
    major = "major"
    critical = "critical"


class IncidentStatus(str, enum.Enum):
    reported = "reported"
    investigating = "investigating"
    closed = "closed"


class IncidentCategory(str, enum.Enum):
    safety = "safety"
    environmental = "environmental"
    quality = "quality"
    security = "security"


class SourceType(str, enum.Enum):
    incident = "incident"
    audit = "audit"
    risk = "risk"
    complaint = "complaint"
    inspection = "inspection"


class ActionStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    completed = "completed"
    overdue = "overdue"


class ActionPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class AssetStatus(str, enum.Enum):
    in_service = "in_service"
    under_maintenance = "under_maintenance"
    decommissioned = "decommissioned"


class SupplierStatus(str, enum.Enum):
    active = "active"
    under_review = "under_review"
    suspended = "suspended"


class DocumentType(str, enum.Enum):
    policy = "policy"
    procedure = "procedure"
    work_instruction = "work_instruction"
    form = "form"
    register = "register"
    permit = "permit"
    certificate = "certificate"


class DocumentStatus(str, enum.Enum):
    current = "current"
    under_review = "under_review"
    outdated = "outdated"
    superseded = "superseded"


class FieldReportType(str, enum.Enum):
    daily_site_report = "daily_site_report"
    safety_inspection = "safety_inspection"
    incident_observation = "incident_observation"
    quality_check = "quality_check"


class FieldReportStatus(str, enum.Enum):
    complete = "complete"
    incomplete = "incomplete"


class AuditStandard(str, enum.Enum):
    iso_9001 = "ISO9001"
    iso_45001 = "ISO45001"
    iso_14001 = "ISO14001"


class AuditStatus(str, enum.Enum):
    scheduled = "scheduled"
    completed = "completed"
    cancelled = "cancelled"


class ComplaintStatus(str, enum.Enum):
    open = "open"
    investigating = "investigating"
    resolved = "resolved"
    closed = "closed"


class ClientStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    prospect = "prospect"


class AgentAuditStatus(str, enum.Enum):
    pending_approval = "pending_approval"
    approved = "approved"
    rejected = "rejected"
    partially_approved = "partially_approved"
    executed = "executed"
    failed = "failed"
    answered = "answered"
