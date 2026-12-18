"""Настройки справочника калькулятора."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app  # noqa: E402

project = "release-management-demo"
author = "Reevan8899"
copyright = "2026, Reevan8899"
release = app.__version__
version = release
language = "ru"
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.doctest",
    "sphinx_rtd_theme",
]
exclude_patterns = ["_build"]
html_theme = "sphinx_rtd_theme"
html_title = f"Калькулятор скидок {release}"
html_show_sourcelink = False
html_static_path = ["_static"]
html_css_files = ["site.css"]
html_theme_options = {"navigation_depth": 3}
autodoc_member_order = "bysource"
autodoc_typehints = "signature"
doctest_global_setup = "from app import calculate_discount, calculate_total"
