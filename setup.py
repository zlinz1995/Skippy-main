from setuptools import setup, find_packages

setup(
    name="identity_recovery",
    version="1.0",
    packages=find_packages(),
    py_modules=["run_recovery_engine"],
    install_requires=[
        "fastapi>=0.115,<1",
        "httpx>=0.28,<1",
        "uvicorn>=0.34,<1",
    ],
    entry_points={
        "console_scripts": [
            "run-recovery=identity_recovery.cli.run_recovery:main",
            "run-recovery-engine=identity_recovery.cli.run_recovery:main",
            "run-recovery-web=identity_recovery.web.run_web:main",
            "qdebug=identity_recovery.cli.run_recovery:main",
            "qrecover=identity_recovery.cli.run_recovery:main",
        ],
    },
)
