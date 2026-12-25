"""Vercel serverless entry point for LeadLine.

Vercel runs this file as a Python function. It simply exposes the
existing Flask app from title_engine.server, so the deployed site
uses the exact same engine and API as a local run. Nothing about
the title generation logic changes.
"""

from title_engine.server import app
