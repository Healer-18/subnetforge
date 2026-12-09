"""Tests for `forge validate` — read-only chain checks, offline-safe."""

from subnetforge import validate


def test_offline_mode_never_touches_network():
    result = validate.run_validation(netuid=1, network="finney", offline=True)
    assert result.mode == "offline"
    assert result.netuid == 1
    assert any("offline" in c.lower() for c in result.checks)
    assert any("100" in c for c in result.checks)  # reference tempo / lock cost


def test_offline_testnet_values():
    result = validate.run_validation(netuid=1, network="test", offline=True)
    assert result.mode == "offline"
    assert any("tTAO" in c for c in result.checks)


def test_validation_degrades_gracefully(monkeypatch):
    """With no SDK and no network, validation degrades instead of crashing."""
    monkeypatch.setattr(validate, "_try_sdk", lambda netuid: None)
    monkeypatch.setattr(validate, "_try_rpc", lambda netuid, network: None)
    result = validate.run_validation(netuid=1, network="finney", offline=False)
    assert result.mode == "offline"
    assert result.checks  # still reports reference values
