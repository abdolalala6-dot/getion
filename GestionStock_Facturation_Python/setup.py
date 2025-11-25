"""
Script d'installation de l'application
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="gestion-stock-facturation",
    version="1.0.0",
    author="TechPro Solutions",
    author_email="contact@techpro.tn",
    description="Application de gestion de stock et facturation pour PME tunisiennes",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/techpro/gestion-stock-facturation",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business :: Financial :: Accounting",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.6.1",
        "reportlab>=4.0.7",
        "openpyxl>=3.11.0",
        "pandas>=2.1.3",
        "python-dotenv>=1.0.0",
        "APScheduler>=3.10.4",
        "cryptography>=41.0.7",
        "Pillow>=10.1.0",
        "matplotlib>=3.8.2",
    ],
    entry_points={
        "console_scripts": [
            "gestion-stock=main:main",
        ],
    },
    include_package_data=True,
)
