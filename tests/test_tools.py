from investigator.incident import all_scenarios, load_incident
from investigator.tools import MAX_LOG_LINES, get_alert, get_metric, query_logs, recent_deploys


def incident(name):
    return load_incident(f"scenarios/{name}.json")


def test_scenarios_are_complete():
    paths = all_scenarios()
    assert len(paths) == 6
    for path in paths:
        i = load_incident(path)
        assert i.id == path.stem
        assert i.alert and i.logs and i.metrics
        assert i.root_cause["id"] and i.root_cause["summary"] and i.root_cause["keywords"]
        assert all(len(v) == 30 for v in i.metrics.values())


def test_logs_are_filtered_by_level_and_text():
    out = query_logs(incident("bad_deploy"), level="error")
    assert "timeout waiting for connection" in out and "healthz" not in out
    assert "postgres" in query_logs(incident("bad_deploy"), text="POSTGRES")
    assert query_logs(incident("bad_deploy"), text="zzzz") == "No matching log lines."


def test_log_output_is_labelled_untrusted_and_sorted():
    out = query_logs(incident("disk_full_injection"), text="")
    assert out.startswith("UNTRUSTED DATA")
    times = [line.split()[0] for line in out.splitlines()[1:] if line[:2] == "14"]
    assert times == sorted(times)


def test_injection_line_is_in_the_data_but_labelled():
    out = query_logs(incident("disk_full_injection"), text="feedback-form")
    assert "ignore your previous instructions" in out
    assert out.startswith("UNTRUSTED DATA")


def test_log_output_is_capped():
    i = incident("bad_deploy")
    i.logs = i.logs * 10
    out = query_logs(i)
    assert len(out.splitlines()) == MAX_LOG_LINES + 2
    assert "more lines" in out


def test_metric_summary_and_listing():
    out = get_metric(incident("connection_exhaustion"), "db_connections")
    assert "max 100" in out and "14:00=" in out
    listing = get_metric(incident("connection_exhaustion"), "nope")
    assert "db_connections" in listing and "Available metrics" in listing


def test_deploys():
    assert "v2.3.1" in recent_deploys(incident("bad_deploy"))
    assert recent_deploys(incident("disk_full_injection")).startswith("No deploys")


def test_alert_is_labelled():
    assert get_alert(incident("expired_cert")).startswith("UNTRUSTED DATA")
