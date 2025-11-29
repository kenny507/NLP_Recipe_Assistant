"""
Setup script for Recipe Assistant.
"""

from setuptools import setup, find_packages

setup(
    name="recipe-assistant",
    version="1.0.0",
    description="Personal Recipe Assistant with Retrieval-Augmented Generation",
    author="Kenny Tran, Rex Wang, Alex Song",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "faiss-cpu>=1.7.4",
        "rank-bm25>=0.2.2",
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "scikit-learn>=1.3.0",
        "beautifulsoup4>=4.12.0",
        "lxml>=4.9.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "tqdm>=4.66.0",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
        "streamlit>=1.28.0",
    ],
    python_requires=">=3.8",
)

