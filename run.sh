#!/usr/bin/env bash
export FLASK_APP=app.py
export FLASK_RUN_PORT=8080
flask run --host=0.0.0.0 --port=8080
