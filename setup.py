from setuptools import setup, find_packages

setup(
    name="sshui",
    version="1.0.0",
    description="SSH Key Manager - GUI and CLI tool for managing SSH keys and configurations",
    author="Your Name",
    author_email="your.email@example.com",
    py_modules=["main"],
    install_requires=[
        "PyGObject>=3.42.0",
    ],
    entry_points={
        "console_scripts": [
            "sshui=main:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)

