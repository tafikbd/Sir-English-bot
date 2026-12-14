def test_project_package_imports():
    import app.config
    import app.models
    assert app.config.settings is not None
