from setuptools import setup, find_packages

setup(
    name="codeflow",
    version="2.2.0",
    description="CLI-Based Codebase Evolution Analyzer - Software Evolution Intelligence Tool",
    author="Software Evolution Research",
    python_requires=">=3.11",
    packages=find_packages(),
    install_requires=[
        "click>=8.1.7",
        "rich>=13.7.0",
        "gitpython>=3.1.40",
        "python-dateutil>=2.8.2",
    ],
    entry_points={
        "console_scripts": [
            "codeflow=codeflow.main:cli",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3.11",
        "Operating System :: MacOS",
        "Topic :: Software Development :: Version Control :: Git",
    ],
)
