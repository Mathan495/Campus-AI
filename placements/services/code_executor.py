
import time
import requests
from django.conf import settings


class CodeExecutionError(Exception):
    pass


def execute_single_test_case(source_code, stdin, expected_output):
    base_url = settings.JUDGE0_API_URL.rstrip("/")

    submission_url = (
        f"{base_url}/submissions/"
        "?base64_encoded=false&wait=false"
    )

    payload = {
        "source_code": source_code,
        "language_id": 71,
        "stdin": stdin,
        "expected_output": expected_output,
        "cpu_time_limit": 2,
        "wall_time_limit": 5,
    }

    try:
        response = requests.post(
            submission_url,
            json=payload,
            timeout=15
        )
        response.raise_for_status()

        token = response.json().get("token")

        if not token:
            raise CodeExecutionError(
                "Judge0 did not return a submission token."
            )

        result_url = f"{base_url}/submissions/{token}"
        deadline = time.monotonic() + 20

        while time.monotonic() < deadline:
            result_response = requests.get(
                result_url,
                params={
                    "base64_encoded": "false",
                    "fields": (
                        "stdout,stderr,status_id,time,memory,"
                        "compile_output,message"
                    ),
                },
                timeout=10
            )

            result_response.raise_for_status()
            result = result_response.json()

            status_id = result.get("status_id")

            if status_id not in (1, 2):
                return result

            time.sleep(1)

        raise CodeExecutionError(
            "Execution timed out. Please try again."
        )

    except requests.RequestException as error:
        raise CodeExecutionError(
            "Unable to connect to Judge0."
        ) from error


def execute_python_test_cases(source_code, test_cases):
    results = []

    for index, test_case in enumerate(test_cases, start=1):

        result = execute_single_test_case(
            source_code=source_code,
            stdin=test_case.input_data,
            expected_output=test_case.expected_output,
        )

        status_id = result.get("status_id")

        results.append({
            "test_case_number": index,
            "passed": status_id == 3,
            "status_id": status_id,
            "stdout": result.get("stdout") or "",
            "stderr": result.get("stderr") or "",
            "compile_output": result.get("compile_output") or "",
            "message": result.get("message") or "",
            "time": result.get("time"),
            "memory": result.get("memory"),
        })

        # Stop after compilation or execution errors.
        if status_id not in (3, 4):
            break

    total = len(test_cases)
    passed = sum(1 for item in results if item["passed"])

    return {
        "results": results,
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "all_passed": total > 0 and passed == total,
    }
