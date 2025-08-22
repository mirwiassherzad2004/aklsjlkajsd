import subprocess
import os

def run_sqlmap(target_url):
    """
    Runs sqlmap against a given target URL.
    """
    results_dir = "results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)

    # Sanitize the filename
    sanitized_target = target_url.replace('http://', '').replace('https://', '').replace('/', '_')
    result_file_path = os.path.join(results_dir, f"sqlmap_{sanitized_target}.txt")

    command = [
        "sqlmap",
        "-u", target_url,
        "--batch",
        "--crawl=1"
    ]

    try:
        with open(result_file_path, "w") as result_file:
            process = subprocess.run(
                command,
                stdout=result_file,
                stderr=subprocess.STDOUT,
                text=True,
                check=True
            )
        return result_file_path, None
    except FileNotFoundError:
        error_message = "sqlmap not found. Please ensure it is installed and in your PATH."
        with open(result_file_path, "w") as result_file:
            result_file.write(error_message)
        return result_file_path, error_message
    except subprocess.CalledProcessError as e:
        error_message = f"sqlmap scan failed with return code {e.returncode}."
        # The output is already written to the file
        return result_file_path, error_message
    except Exception as e:
        error_message = f"An unexpected error occurred: {str(e)}"
        with open(result_file_path, "w") as result_file:
            result_file.write(error_message)
        return result_file_path, error_message
