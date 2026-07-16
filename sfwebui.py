        """
        Returns:
            dict: Scan results
        """
        import subprocess
        import uuid
        import os
        import shutil

        if not url:
            return {"status": "error", "message": "No URL provided"}

        scan_id = str(uuid.uuid4())

        # Use absolute path for output, ensure it's writable
        output_dir = os.path.abspath(
            os.path.join(os.getcwd(), "sandbox_out", scan_id)
        )
        os.makedirs(output_dir, exist_ok=True)

        # ---------------------------------------------------------------------
        # Docker Availability Check
        #
        # Render and most PaaS platforms do not support Docker-in-Docker (DinD),
        # which is required by the Safe Link Analysis Sandbox to launch
        # isolated analysis containers.
        #
        # Instead of crashing with:
        #   [Errno 2] No such file or directory: 'docker'
        #
        # show a clear explanation to the user.
        # ---------------------------------------------------------------------
        if shutil.which("docker") is None:
            return {
                "status": "error",
                "message": (
                    "Safe Link Analysis Sandbox is unavailable in this hosted demo "
                    "because Render does not support Docker-in-Docker (DinD), which "
                    "is required to launch isolated analysis containers.\n\n"
                    "To experience the complete sandbox functionality, please clone "
                    "the PRISM repository and run it locally using Docker.\n\n"
                    "GitHub Repository:\n"
                    "https://github.com/sharvari-09/PRISM"
                )
            }

        # Docker command
        # Mount the output directory inside the sandbox container
        cmd = [
            "docker",
            "run",
            "--rm",
            "-v",
            f"{output_dir}:/out",
            "spiderfoot-sandbox",
            url
        ]

        runner_log_file = os.path.join(output_dir, "runner.log")
        runner_output = ""

        try:
            # 200-second timeout
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=200
            )

            runner_output = result.stdout

            if result.stderr:
                runner_output += "\n[STDERR]\n" + result.stderr

        except subprocess.TimeoutExpired as e:
            runner_output = (
                (e.stdout or "")
                + "\n\n[HOST] Analysis timed out after 200 seconds."
            )

        except Exception as e:
            return {"status": "error", "message": str(e)}

        # Always save runner process log
        try:
            with open(runner_log_file, "w") as f:
                f.write(runner_output)
        except Exception:
            pass
