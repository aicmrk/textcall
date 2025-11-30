from setuptools import find_packages, setup


setup(
    name="textcall",
    version="1.0.0",
    description="Deterministic Copy | Fill protocol for LLM tool selection.",
    author="Open Source Community",
    python_requires=">=3.8",
    packages=find_packages(exclude=("tests", "examples")),
    include_package_data=True,
    install_requires=[],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
