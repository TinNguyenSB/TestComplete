# Which Jenkins job parameters reach this test, and through which channel.
# Jenkins gives every job parameter to the build step as an environment variable; the "TestComplete Test" step
# can also pass values with /PSVar:NAME=${NAME} in "Additional command-line arguments".
from tc import Log, ProjectSuite, aqEnvironment
import ctypes
import os

NAMES = ['APP_VERSION_TO_TEST', 'APP_REPOSITORY', 'APP_TARGET', 'PREINSTALLED_VERSION']


def _suite_value(projectSuite, variableName, fallbackName=None):
    # project suite variable (set by /PSVar) first, environment variable as the fallback
    variables = projectSuite.Variables
    if variables.VariableExists(variableName):
        value = variables.VariableByName[variableName]
        if value is not None and str(value).strip():
            return str(value).strip()
    return aqEnvironment.GetEnvironmentVariable(fallbackName or variableName)


def _process_env(name):
    # the environment block of this TestExecute / TestComplete process (Win32)
    buf = ctypes.create_unicode_buffer(32767)
    n = ctypes.windll.kernel32.GetEnvironmentVariableW(name, buf, 32767)
    return buf.value if n else None


def _result(line):
    # summary file next to the .pjs: <workspace>\TC110605_JenkinsParams\JenkinsValues-result.txt
    with open(os.path.join(ProjectSuite.Path, "JenkinsValues-result.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")
    Log.Message(line)


def CheckJobParameters():
    open(os.path.join(ProjectSuite.Path, "JenkinsValues-result.txt"), "w").close()
    _result("Jenkins BUILD_NUMBER as environment variable: %r" % aqEnvironment.GetEnvironmentVariable("BUILD_NUMBER"))
    variables = ProjectSuite.Variables
    for n in NAMES:
        psvar = variables.VariableByName[n] if variables.VariableExists(n) else "(not passed)"
        _result("%-21s /PSVar=%s | aqEnvironment=%s | os.environ=%s | process env=%s"
                % (n, psvar, aqEnvironment.GetEnvironmentVariable(n) or "(empty)", os.environ.get(n), _process_env(n)))
    target = _suite_value(ProjectSuite, "APP_TARGET")
    version = _suite_value(ProjectSuite, "APP_VERSION_TO_TEST")
    if not target or not version:
        _result("RESULT: values missing -> application not started")  # before Log.Error: the item stops on error
        Log.Error("Application has not been started: APP_TARGET=%r, APP_VERSION_TO_TEST=%r" % (target, version))
    else:
        _result("RESULT: application would start from %s, version %s" % (target, version))
