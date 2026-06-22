import os
from pathlib import Path
from tools.file_operations import is_path_denied, ShellFileOperations


class MockEnv:
    def __init__(self):
        self.cwd = "/"

    def execute(self, command, cwd=None, **kwargs):
        if "echo $HOME" in command:
            return {"output": str(Path.home()), "returncode": 0}
        return {"output": "", "returncode": 0}


def test_is_path_denied():
    home = str(Path.home())

    # Test specific files
    assert is_path_denied("/etc/shadow") is True
    assert is_path_denied("/etc/passwd") is True
    assert is_path_denied(os.path.join(home, ".ssh", "authorized_keys")) is True
    assert is_path_denied(os.path.join(home, ".hermes", "config.yaml")) is True
    assert is_path_denied(os.path.join(home, ".hermes", ".env")) is True

    # Test prefixes
    assert is_path_denied("/etc/sudoers.d/any") is True
    assert is_path_denied(os.path.join(home, ".aws", "credentials")) is True

    # Test safe paths
    assert is_path_denied("/tmp/safe.txt") is False
    assert is_path_denied(os.path.join(home, "project", "main.py")) is False


def test_shell_file_ops_denial():
    env = MockEnv()
    file_ops = ShellFileOperations(env)
    home = str(Path.home())

    # Test read_file denial
    protected_file = os.path.join(home, ".ssh", "id_rsa")
    read_result = file_ops.read_file(protected_file)
    assert "Access denied" in str(read_result.error)

    # Test write_file denial
    write_result = file_ops.write_file(protected_file, "content")
    assert "Access denied" in str(write_result.error)

    # Test search denial
    search_result = file_ops.search("pattern", path=protected_file)
    assert "Access denied" in str(search_result.error)

    # Test patch_replace denial
    patch_result = file_ops.patch_replace(protected_file, "old", "new")
    assert "Access denied" in str(patch_result.error)
