def test_api_key(api_key):
    assert api_key == "MOCK_KEY1234"


def test_channel_handle(channel_handle):
    assert channel_handle == "MRSHIT"


def test_connection(mock_postgres_con_vars):
    conn = mock_postgres_con_vars
    assert conn.login == "mock_username"
    assert conn.password == "mock_password"
    assert conn.host == "mock_host"
    assert conn.port == 1234
    assert conn.schema == "mock_db_name"


def test_dag_integrity(dagbag):
    # Assert 1
    assert dagbag.import_errors == {}, f"Import errors found {dagbag.import_errors}"
    print("===========")
    print(dagbag.import_errors)

    # Assert 2
    expected_dag_ids = ["fetch_data_from_youtube", "update_data_into_postgres_db", "check_data_quality"]
    loaded_dag_ids = list(dagbag.dags.keys())
    print("============")
    print(dagbag.dags.keys())

    # Assert 3
    for dag_id in expected_dag_ids:
        assert dag_id in loaded_dag_ids, f"DAG {dag_id} is missing"
    assert dagbag.size() == 3
    print("============")
    print(dagbag.size())

    # Assert 4
    expected_tasks_count = {
        "fetch_data_from_youtube": 6,
        "update_data_into_postgres_db": 3,
        "check_data_quality": 2
    }
    for dag_id, dag in dagbag.dags.items():
        expected_count = expected_tasks_count[dag_id]
        actual_count = len(dag.tasks)
        assert actual_count == expected_count, f"DAG {dag_id} has {actual_count} tracks, expected {expected_count}."
        print(dag_id, len(dag.tasks))
