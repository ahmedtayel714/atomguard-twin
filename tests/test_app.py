"""Smoke tests for the AtomGuard Twin Flask API and risk engine."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as atomguard  # noqa: E402


@pytest.fixture
def client():
    atomguard.generator.set_scenario('normal')
    atomguard.generator.override.clear()
    with atomguard.app.test_client() as c:
        yield c


def test_csv_loads_from_any_working_directory():
    assert len(atomguard.generator.data_rows) > 1


def test_index_page(client):
    assert client.get('/').status_code == 200


def test_stream_payload_shape(client):
    body = client.get('/api/stream').get_json()
    assert set(body) == {'sensors', 'analysis', 'time'}
    assert set(body['sensors']) == {'temperature', 'radiation', 'humidity', 'pressure'}
    assert body['analysis']['riskLevel'] in {'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'}


def test_thresholds(client):
    body = client.get('/api/thresholds').get_json()
    assert body['radiation']['critical'] == 5.0


@pytest.mark.parametrize('scenario', ['normal', 'radiation', 'temperature', 'humidity'])
def test_valid_scenarios(client, scenario):
    assert client.post(f'/api/scenario/{scenario}').status_code == 200


def test_invalid_scenario(client):
    assert client.post('/api/scenario/meltdown').status_code == 400


def test_radiation_scenario_is_critical(client):
    client.post('/api/scenario/radiation')
    body = client.get('/api/stream').get_json()
    assert body['sensors']['radiation'] >= 6.0
    assert body['analysis']['hasCritical'] is True


def test_set_and_clear_sensor_override(client):
    assert client.post('/api/set_sensor', json={'sensor': 'pressure', 'value': 130}).status_code == 200
    assert client.get('/api/stream').get_json()['sensors']['pressure'] == 130.0
    assert client.post('/api/set_sensor', json={'sensor': 'pressure', 'value': ''}).status_code == 200
    assert 'pressure' not in atomguard.generator.override


@pytest.mark.parametrize('payload', [None, {}, {'sensor': 'pressure', 'value': 'abc'},
                                     {'sensor': 'pressure', 'value': [1]}, {'sensor': 'gas', 'value': 1}])
def test_bad_sensor_requests_return_400(client, payload):
    assert client.post('/api/set_sensor', json=payload).status_code == 400


def test_engine_low_risk_for_baseline():
    engine = atomguard.AILogicEngine()
    result = engine.analyze({'temperature': 290.0, 'radiation': 0.1, 'humidity': 40.0, 'pressure': 100.0})
    assert result['riskLevel'] == 'LOW'
    assert result['maintenanceRequired'] == 'No'


def test_engine_critical_for_multiple_faults():
    engine = atomguard.AILogicEngine()
    result = engine.analyze({'temperature': 360.0, 'radiation': 6.0, 'humidity': 40.0, 'pressure': 100.0})
    assert result['riskLevel'] == 'CRITICAL'
    assert result['maintenanceRequired'] == 'Yes (Immediate)'
