import pytest
from app.validators.email_validator import EmailValidator


def test_valid_syntax_and_mx():
    """Test standard valid email with active MX."""
    res = EmailValidator.validate_email("support@google.com", check_mx=True)
    assert res["is_valid"] is True
    assert res["domain"] == "google.com"
    assert res["mx_exists"] is True
    assert res["is_role_account"] is True
    assert res["deliverability_score"] >= 75.0


def test_invalid_syntax():
    """Test malformed email formats."""
    res = EmailValidator.validate_email("notanemail", check_mx=False)
    assert res["is_valid"] is False
    assert res["status"] == "invalid_syntax"

    res2 = EmailValidator.validate_email("user@@domain..com", check_mx=False)
    assert res2["is_valid"] is False
    assert res2["status"] == "invalid_syntax"


def test_disposable_email_detection():
    """Test detection and rejection of disposable domains."""
    res = EmailValidator.validate_email("scammer123@mailinator.com", check_mx=False)
    assert res["is_valid"] is False
    assert res["status"] == "disposable"
    assert "Disposable" in res["reason"]

    res2 = EmailValidator.validate_email("test@tempmail.com", check_mx=False)
    assert res2["is_valid"] is False
    assert res2["status"] == "disposable"


def test_non_existent_domain_mx():
    """Test domain with no MX records."""
    res = EmailValidator.validate_email("user@nonexistent-fake-domain-123456789.com", check_mx=True)
    assert res["is_valid"] is False
    assert res["status"] == "no_mx_records"
    assert res["mx_exists"] is False
    assert res["deliverability_score"] <= 10.0


def test_role_account_flagging():
    """Test role email classification."""
    res_role = EmailValidator.validate_email("sales@microsoft.com", check_mx=True)
    assert res_role["is_valid"] is True
    assert res_role["is_role_account"] is True
    assert res_role["status"] == "role_account"

    res_personal = EmailValidator.validate_email("satya.nadella@microsoft.com", check_mx=True)
    assert res_personal["is_valid"] is True
    assert res_personal["is_role_account"] is False
    assert res_personal["status"] == "verified_deliverable"
